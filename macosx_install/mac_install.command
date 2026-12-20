#!/bin/bash
#
# MAICA ChatSubmod - macOS 安装脚本
# 适用于 Ren'Py 6.99 / darwin-x86_64 的 MAS macOS 构建。
#
# 用法:
#   ./macosx_install/mac_install.command
#   ./macosx_install/mac_install.command --app "/Applications/MAS.app"
#   ./macosx_install/mac_install.command --app "/Applications/MAS.app" --game "/Applications/MAS.app/Contents/Resources/autorun"
#   ./macosx_install/mac_install.command --app "/Applications/MAS.app" --shim-only --yes
#
# 选项:
#   --app PATH       .app 路径(不填则自动探测/交互询问)
#   --game PATH      游戏根目录(不填则按 .app 结构推断)
#   --shim-only      只安装运行库补丁, 不动 game/ 与 characters/
#   -y, --yes        不询问, 直接执行
#   --resign         修改后强制 ad-hoc 重签
#   --no-resign      不重签
#   -h, --help       显示帮助
#
# 退出码: 0 成功 / 1 失败 / 2 用户取消

set -u
set -o pipefail

PROG="macosx_install/mac_install.command"
PKG_DIR=$(cd "$(dirname "$0")/.." && pwd) || exit 1
PKG_SHIM_DIR="$PKG_DIR/Contents/MacOS/lib/darwin-x86_64/Lib"
PKG_GAME_DIR="$PKG_DIR/game"
PKG_CHAR_DIR="$PKG_DIR/characters"
MAGICK_PATH="Submods/MAICA_ChatSubmod/macosx/magick"

APP=""
GAME_BASE=""
SHIM_ONLY=0
ASSUME_YES=0
RESIGN_MODE="ask"
INTERACTIVE=0
[ -t 0 ] && INTERACTIVE=1

say()  { printf '%s\n' "$*"; }
warn() { printf '[!] %s\n' "$*" >&2; }
step() { printf '  - %s\n' "$*"; }

pause_if_interactive() {
    [ "$INTERACTIVE" -eq 1 ] || return 0
    printf '\n按回车关闭本窗口...'
    read -r _ || true
}

die() {
    printf '[x] %s\n' "$*" >&2
    pause_if_interactive
    exit 1
}

show_help() {
    cat <<'EOF'
MAICA ChatSubmod - macOS 安装脚本

把 mac 包里的两处内容分别送到正确位置:
  1) game/ 与 characters/        -> 游戏根目录
  2) Contents/.../Lib/*.py       -> .app 内部的 python 运行库目录

用法:
  ./macosx_install/mac_install.command [选项]

选项:
  --app PATH       指定 .app(脚本会先自动寻找)
  --game PATH      指定游戏根目录, 覆盖自动推断
  --shim-only      只安装运行库补丁(适合已经装好子模组、只想补依赖的情况)
  -y, --yes        不询问, 直接执行
  --resign         修改后强制执行 ad-hoc 重签
  --no-resign      不重签
  -h, --help       显示本帮助

说明:
  - 本脚本不会删除任何文件, 只会写入/覆盖同名文件。
  - 修改 .app 会使原有代码签名失效; 检测到签名时脚本会询问是否重签。
EOF
}

# 把终端拖入的路径还原成可用路径(去掉引号、把 "\ " 还原成空格)。
normalize_path() {
    local p
    p="$1"
    p=${p%$'\r'}
    p=${p#\"}
    p=${p%\"}
    p=${p#\'}
    p=${p%\'}
    p=${p//\\ / }
    printf '%s' "$p"
}

confirm() {
    local question default answer
    question="$1"
    default="${2:-y}"

    if [ "$ASSUME_YES" -eq 1 ]; then
        say "$question -> --yes 自动确认"
        return 0
    fi

    if [ "$INTERACTIVE" -ne 1 ]; then
        warn "$question -> 非交互环境, 按默认值($default)处理"
        if [ "$default" = "y" ]; then return 0; else return 1; fi
    fi

    if [ "$default" = "y" ]; then
        printf '%s [Y/n] ' "$question"
    else
        printf '%s [y/N] ' "$question"
    fi

    read -r answer
    [ -z "$answer" ] && answer="$default"

    case "$answer" in
        y|Y|yes|YES|是|好) return 0 ;;
        *) return 1 ;;
    esac
}

is_game_app() {
    local app f
    app="$1"
    [ -d "$app" ] || return 1
    case "$app" in
        *.app) : ;;
        *) return 1 ;;
    esac
    [ -d "$app/Contents/MacOS" ] || return 1

    if [ -d "$app/Contents/Resources/autorun/game" ] || [ -d "$app/Contents/MacOS/game" ]; then
        return 0
    fi

    for f in "$app/Contents/MacOS/"*.py; do
        [ -e "$f" ] && return 0
    done

    return 1
}

CANDIDATES=""

add_candidate() {
    local app
    app="$1"
    case "$CANDIDATES" in
        *"$app"$'\n'*) return 0 ;;
    esac
    CANDIDATES="${CANDIDATES}${app}"$'\n'
}

collect_candidates() {
    local dir app
    for dir in "$PKG_DIR" "$PKG_DIR/.." "$PKG_DIR/../.." "$HOME/Applications" "/Applications"; do
        [ -d "$dir" ] || continue
        for app in "$dir"/*.app; do
            [ -d "$app" ] || continue
            is_game_app "$app" || continue
            case "$(basename "$app")" in
                *MAS*|*mas*|*Monika*|*monika*|*Doki*|*doki*) add_candidate "$app" ;;
            esac
        done
    done
}

prompt_app_path() {
    local input
    say "请把 MAS 的 .app 拖进本窗口, 然后回车(也可以直接输入路径):"
    read -r input || true
    input=$(normalize_path "$input")
    [ -n "$input" ] || die "没有提供 .app 路径"
    APP="$input"
}

choose_app() {
    local count choice line i picked

    count=$(printf '%s' "$CANDIDATES" | grep -c . )
    [ -n "$count" ] || count=0

    if [ "$count" -eq 0 ]; then
        warn "没有在常见位置找到 MAS 的 .app"
        prompt_app_path
        return 0
    fi

    if [ "$count" -eq 1 ]; then
        APP=$(printf '%s' "$CANDIDATES" | grep . | head -n 1)
        say "自动找到 .app: $APP"
        return 0
    fi

    say "找到多个候选 .app:"
    i=0
    printf '%s' "$CANDIDATES" | grep . | while read -r line; do
        i=$((i + 1))
        printf '  %d) %s\n' "$i" "$line"
    done

    printf '请选择序号(直接回车取消): '
    read -r choice || true
    [ -n "$choice" ] || { say "已取消."; exit 2; }

    case "$choice" in
        ''|*[!0-9]*) die "无效的序号: $choice" ;;
    esac
    [ "$choice" -ge 1 ] && [ "$choice" -le "$count" ] || die "序号超出范围: $choice"

    picked=$(printf '%s' "$CANDIDATES" | grep . | sed -n "${choice}p")
    [ -n "$picked" ] || die "没有读到所选路径"
    APP="$picked"
}

detect_base() {
    local app draft
    app="$1"
    for draft in "$app/Contents/Resources/autorun" "$app/Contents/MacOS" "$(dirname "$app")"; do
        if [ -d "$draft/game" ]; then
            printf '%s' "$draft"
            return 0
        fi
    done
    return 1
}

detect_lib() {
    local app base draft
    app="$1"
    base="$2"

    for draft in \
        "$app/Contents/MacOS/lib/darwin-x86_64/Lib" \
        "$app/Contents/MacOS/lib/darwin-x86_64/lib/python2.7"; do
        if [ -d "$draft" ]; then
            printf '%s' "$draft"
            return 0
        fi
    done

    if [ -n "$base" ]; then
        for draft in \
            "$base/lib/darwin-x86_64/Lib" \
            "$base/lib/darwin-x86_64/lib/python2.7"; do
            if [ -d "$draft" ]; then
                printf '%s' "$draft"
                return 0
            fi
        done
    fi

    return 1
}

describe_runtime_dirs() {
    local app base
    app="$1"
    base="$2"

    say "已探测到的运行时目录:"
    if [ -d "$app/Contents/MacOS/lib" ]; then
        ls -1 "$app/Contents/MacOS/lib" | sed 's/^/    .app: /'
    else
        say "    .app: 缺少 Contents/MacOS/lib"
    fi

    if [ -n "$base" ] && [ -d "$base/lib" ]; then
        ls -1 "$base/lib" | sed 's/^/    游戏根目录: /'
    fi
}

copy_tree() {
    local src dst
    src="$1"
    dst="$2"
    [ -d "$src" ] || return 1
    mkdir -p "$dst" || return 1
    cp -R "$src/." "$dst/" || return 1
    return 0
}

install_game() {
    local base
    base="$1"

    step "合并 game/ -> $base/game"
    copy_tree "$PKG_GAME_DIR" "$base/game" || return 1
    # 部分解压工具会丢失可执行位，重签前恢复。
    chmod u+x "$base/game/$MAGICK_PATH" || return 1

    if [ -d "$PKG_CHAR_DIR" ]; then
        step "合并 characters/ -> $base/characters"
        copy_tree "$PKG_CHAR_DIR" "$base/characters" || return 1
    fi

    return 0
}

install_shims() {
    local lib count f name
    lib="$1"
    count=0

    for f in "$PKG_SHIM_DIR"/*.py; do
        [ -f "$f" ] || continue
        name=$(basename "$f")
        cp -f "$f" "$lib/$name" || return 1
        count=$((count + 1))
    done

    if [ "$count" -eq 0 ]; then
        warn "$PKG_SHIM_DIR 中没有找到任何 .py 补丁"
        return 1
    fi

    step "复制 $count 个运行库补丁 -> $lib"

    for f in "$PKG_SHIM_DIR"/*.py; do
        [ -f "$f" ] || continue
        name=$(basename "$f")
        [ -f "$lib/$name" ] || { warn "校验失败: $lib/$name 不存在"; return 1; }
        cmp -s "$f" "$lib/$name" || { warn "校验失败: $lib/$name 内容不一致"; return 1; }
    done

    return 0
}

app_is_signed() {
    command -v codesign >/dev/null 2>&1 || return 1
    codesign -dv "$1" >/dev/null 2>&1
}

handle_signature() {
    local app
    app="$1"

    if ! app_is_signed "$app"; then
        say "未检测到代码签名, 无需重签."
        return 0
    fi

    warn "该 .app 带有代码签名, 写入内容后原签名会失效."

    if [ "$RESIGN_MODE" = "no" ]; then
        say "按 --no-resign 跳过重签. 若启动报错, 手动执行:"
        say "    codesign --force --deep --sign - \"$app\""
        return 0
    fi

    if [ "$RESIGN_MODE" = "ask" ]; then
        if ! confirm "现在做 ad-hoc 重签吗? (会去掉公证信息, 但本机可以运行)" y; then
            say "已跳过重签. 若启动报错, 手动执行:"
            say "    codesign --force --deep --sign - \"$app\""
            return 0
        fi
    fi

    step "重签: codesign --force --deep --sign - ..."
    if codesign --force --deep --sign - "$app" >/dev/null 2>&1; then
        say "  重签完成."
    else
        warn "重签失败. 手动执行: codesign --force --deep --sign - \"$app\""
    fi

    return 0
}

main() {
    # ---- 参数 ----
    while [ $# -gt 0 ]; do
        case "$1" in
            --app)
                [ $# -ge 2 ] || die "--app 需要一个路径"
                APP=$(normalize_path "$2")
                shift 2
                ;;
            --app=*)
                APP=$(normalize_path "${1#--app=}")
                shift
                ;;
            --game)
                [ $# -ge 2 ] || die "--game 需要一个路径"
                GAME_BASE=$(normalize_path "$2")
                shift 2
                ;;
            --game=*)
                GAME_BASE=$(normalize_path "${1#--game=}")
                shift
                ;;
            --shim-only)
                SHIM_ONLY=1
                shift
                ;;
            -y|--yes)
                ASSUME_YES=1
                shift
                ;;
            --resign)
                RESIGN_MODE="yes"
                shift
                ;;
            --no-resign)
                RESIGN_MODE="no"
                shift
                ;;
            -h|--help)
                show_help
                exit 0
                ;;
            *)
                die "未知参数: $1 (用 --help 查看用法)"
                ;;
        esac
    done

    say "MAICA ChatSubmod - macOS 安装"
    say "包目录: $PKG_DIR"

    if [ "$(uname -s)" != "Darwin" ]; then
        warn "当前系统不是 macOS($(uname -s)), 继续执行可能不会生效."
        confirm "仍然继续吗?" n || { say "已取消."; exit 2; }
    fi

    if [ ! -d "$PKG_SHIM_DIR" ]; then
        die "找不到 $PKG_SHIM_DIR
请完整解压 -macosx.zip，保留 macosx_install 与 Contents 的相对位置。"
    fi
    if [ "$SHIM_ONLY" -eq 0 ] && [ ! -f "$PKG_GAME_DIR/$MAGICK_PATH" ]; then
        die "找不到 game/$MAGICK_PATH，请使用完整的 -macosx.zip 发行包。"
    fi

    # ---- 定位 .app ----
    if [ -z "$APP" ]; then
        collect_candidates
        choose_app
    fi

    [ -n "$APP" ] || die "没有指定 .app"
    is_game_app "$APP" || die "$APP 看起来不是一个 Ren'Py 游戏 .app(缺少 Contents/MacOS 或 game)"

    APP=$(cd "$APP" && pwd) || die "无法进入 $APP"
    say "目标 .app: $APP"

    # ---- 定位游戏根目录 ----
    if [ -z "$GAME_BASE" ]; then
        GAME_BASE=$(detect_base "$APP") || GAME_BASE=""
    fi

    if [ "$SHIM_ONLY" -eq 0 ] && [ -z "$GAME_BASE" ]; then
        die "无法确定游戏根目录.
6.99 的 mac 构建通常位于 <app>/Contents/Resources/autorun.
可以这样重新运行: $PROG --app \"$APP\" --game \"<你的游戏根目录>\""
    fi

    if [ -n "$GAME_BASE" ] && [ ! -d "$GAME_BASE" ]; then
        die "游戏根目录不存在: $GAME_BASE"
    fi

    # ---- 定位运行库目录 ----
    LIB_DIR=$(detect_lib "$APP" "$GAME_BASE") || LIB_DIR=""
    if [ -z "$LIB_DIR" ]; then
        describe_runtime_dirs "$APP" "$GAME_BASE"
        die "没有找到 darwin-x86_64 的 python 运行库目录.
本补丁只适用于 Ren'Py 6.99 / x86_64 的 mac 构建; Ren'Py 7/8 的目录名不同(py2-darwin-* / py3-*), 不要手动塞进去."
    fi

    say "游戏根目录: ${GAME_BASE:-<未使用>}"
    say "运行库目录: $LIB_DIR"

    [ -w "$LIB_DIR" ] || die "没有写入权限: $LIB_DIR
请先把 .app 从 dmg/只读卷复制到 ~/Applications 或 /Applications 再运行."
    if [ "$SHIM_ONLY" -eq 0 ]; then
        [ -w "$GAME_BASE" ] || die "没有写入权限: $GAME_BASE"
    fi

    # ---- 摘要 ----
    say ""
    say "即将执行:"
    if [ "$SHIM_ONLY" -eq 0 ]; then
        say "  1) 合并 game/ 与 characters/ 到游戏根目录(覆盖同名文件, 不删除其它文件)"
    else
        say "  1) 跳过 game/ 与 characters/ (--shim-only)"
    fi
    say "  2) 把运行库补丁写入 $LIB_DIR"
    say ""

    confirm "继续安装吗?" y || { say "已取消."; exit 2; }

    # ---- 执行 ----
    if [ "$SHIM_ONLY" -eq 0 ]; then
        install_game "$GAME_BASE" || die "安装 game/characters 失败, 请检查磁盘空间与权限."
    fi

    install_shims "$LIB_DIR" || die "安装运行库补丁失败."

    handle_signature "$APP"

    say ""
    say "完成. 启动游戏后可在 Console 中验证:"
    say "    import Cookie, cgi, hmac"
    say "    Cookie.__file__"
    say "输出应指向 $LIB_DIR/Cookie.py"
    say ""
    say "如果启动时提示应用已损坏: xattr -cr \"$APP\", 再执行 codesign --force --deep --sign - \"$APP\""

    pause_if_interactive
    return 0
}

main "$@"
