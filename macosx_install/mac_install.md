# macOS 安装说明

请下载 `MAICA_ChatSubmod-<版本>-macosx.zip`。Windows、Android 和 Linux 使用 `-generic.zip`。

## 为什么 mac 包是分开的

macOS 发行包内的 `game/Submods/MAICA_ChatSubmod/macosx/magick` 用于生成图片缩略图，无需单独安装 ImageMagick。该文件由发布流程构建，源码压缩包和 `-generic.zip` 均不包含它。

macOS 包还包含 `Contents/` 目录，里面是 7 个 Python 2 标准库模块。

```
Contents/MacOS/lib/darwin-x86_64/Lib/
    Cookie.py  Queue.py  _markupbase.py  cgi.py
    hmac.py    htmlentitydefs.py        markupbase.py
```

Ren'Py 6.99 自带的 py2 标准库做过裁剪，`requests` / `urllib3` / `sgmllib` 在运行时会 `import Cookie`、`cgi`、`hmac`、`htmlentitydefs`、`markupbase`、`_markupbase`，少了这些就会报 `No module named ...`。Windows 包把这批文件放在 `lib/windows-i686/Lib/`，解压合并到游戏目录即可；macOS 上的对应目录却在 `.app` **包内部**，和 `game/` 不是同一个落点，所以没法用一次复制搞定。

**两个落点：**

| 内容 | 目标位置 |
| --- | --- |
| `game/`、`characters/` | 游戏根目录，6.99 打包产物为 `MAS.app/Contents/Resources/autorun/` |
| `Contents/MacOS/lib/darwin-x86_64/Lib/*.py` | `MAS.app/Contents/MacOS/lib/darwin-x86_64/Lib/` |

> 把整个 zip 合并进 `Contents/Resources/autorun` 会让补丁落到 `autorun/Contents/...`，**不会生效**。把整个 zip 合并进 `.app` 根目录又会让 `game/` 落到 `MAS.app/game`，**子模组不会加载**。

## 一键安装（推荐）

1. 关闭游戏。
2. 把 `.app` 放到可写位置（`~/Applications` 或 `/Applications`）。不要直接从 dmg 里运行，只读卷写不进去。
3. 完整解压 `MAICA_ChatSubmod-<版本>-macosx.zip`，保持 `macosx_install/`、`game/`、`characters/` 和 `Contents/` 在同一目录。
4. 双击 [macosx_install/mac_install.command](mac_install.command)。
   - 若解压工具丢失了执行权限，在终端进入解压后的根目录，执行
     ```
     chmod +x macosx_install/mac_install.command && ./macosx_install/mac_install.command
     ```
5. 按提示确认 `.app`（脚本会先在解压目录、父目录、`~/Applications`、`/Applications` 里找名字带 MAS / Monika / Doki 的 `.app`，也可以直接把 `.app` 拖进终端窗口）。
6. 看一遍摘要，确认后回车。脚本会依次合并 `game/`、`characters/`，写入 7 个补丁，并在检测到代码签名时询问是否 ad-hoc 重签。
7. 启动游戏，打开 Console，执行：

   ```
   import Cookie, cgi, hmac
   Cookie.__file__
   ```

   输出应当指向 `.../MAS.app/Contents/MacOS/lib/darwin-x86_64/Lib/Cookie.py`。如果仍然报 `No module named Cookie`，说明补丁没进对目录，请看下一节的排查。

### 脚本参数

```
./macosx_install/mac_install.command                        # 交互式
./macosx_install/mac_install.command --app "/Applications/MAS.app"
./macosx_install/mac_install.command --app "/Applications/MAS.app" --game "<游戏根目录>"
./macosx_install/mac_install.command --app "/Applications/MAS.app" --shim-only --yes
```

| 参数 | 作用 |
| --- | --- |
| `--app PATH` | 指定 `.app`，跳过自动探测 |
| `--game PATH` | 指定游戏根目录，跳过推断 |
| `--shim-only` | 只写运行库补丁，不动 `game/` 和 `characters/`（已经装好子模组、只补依赖时用） |
| `-y` / `--yes` | 不询问，直接执行 |
| `--resign` / `--no-resign` | 强制重签 / 不重签 |
| `-h` / `--help` | 帮助 |

脚本的安全边界：**不删除任何文件**，只写入或覆盖同名文件；`game/`、`characters/` 是递归合并，不会清空目录里已有的其它内容。

## 手动安装

不想跑脚本就手动做两步，务必分开操作：

1. **游戏内容**：解压 zip，把 `game/`、`characters/` 合并进 `MAS.app/Contents/Resources/autorun/`（对应 Windows 下“合并到游戏根目录”的位置）。
2. **运行库补丁**：右键 `MAS.app` → 显示包内容 → 进入 `Contents/MacOS/lib/darwin-x86_64/Lib/`，把 zip 里 `Contents/MacOS/lib/darwin-x86_64/Lib/` 下的 7 个 `.py` 复制进去。目录已存在时直接粘贴、选择“合并”。

如果图片缩略图无法显示，在游戏根目录运行以下命令，恢复执行权限并检查 ImageMagick 是否能启动。

```
chmod u+x game/Submods/MAICA_ChatSubmod/macosx/magick
game/Submods/MAICA_ChatSubmod/macosx/magick -version
```

## 支持的构建布局

脚本按以下顺序寻找运行库目录，找到第一个就停：

1. `<App>.app/Contents/MacOS/lib/darwin-x86_64/Lib` — Ren'Py 6.99 正常打包产物
2. `<App>.app/Contents/MacOS/lib/darwin-x86_64/lib/python2.7`
3. `<游戏根目录>/lib/darwin-x86_64/Lib`
4. `<游戏根目录>/lib/darwin-x86_64/lib/python2.7` — 工程目录式（`.app` 只是启动器，`game/`、`lib/` 与 `.app` 并排）的构建

游戏根目录按 `Contents/Resources/autorun` → `Contents/MacOS` → `.app` 所在目录的顺序推断，都找不到时必须用 `--game` 指定。

## 常见问题

**启动时提示“MAS 已损坏，无法打开”或签名错误**

修改 `.app` 内容会让原签名失效。处理办法：

```
xattr -cr "/Applications/MAS.app"
codesign --force --deep --sign - "/Applications/MAS.app"
```

脚本在检测到签名时会主动询问是否做 ad-hoc 重签；重签只保证本机能跑，不再有公证。

**脚本说找不到 `darwin-x86_64` 运行库目录**

那不是 Ren'Py 6.99 的 x86_64 mac 构建。Ren'Py 7/8 的目录名是 `py2-darwin-*`、`py3-mac-universal` 之类，本补丁是 py2 专用，塞进去反而可能覆盖同名的 py3 模块（例如 `_markupbase`），所以脚本会直接中止。请把 `<App>.app/Contents/MacOS/lib` 的列表反馈给维护者。

**Apple Silicon 能用吗**

本包的 ImageMagick 以 macOS 10.15 为最低构建目标，和 Ren'Py 6.99 一样使用 x86_64 架构。在 Apple Silicon 上需要 Rosetta 2，安装步骤相同。

**已经装过旧版本，怎么升级**

直接对同一个 `.app` 再跑一次脚本即可，同名文件会被覆盖。想回滚就重新安装旧版本包。

**卸载**

- 子模组：删除游戏根目录下的 `game/Submods/MAICA_ChatSubmod/`。
- 运行库补丁：删除 `.app` 里 `Contents/MacOS/lib/darwin-x86_64/Lib/` 下那 7 个 `.py`（它们不属于原版运行时，删掉不会影响别的功能）。

## 不适用的情况

- Ren'Py 8 / py3 的 MAS 构建（例如移动端分支）：不需要这 7 个 py2 模块，也不要把它们放进去。
- 自己裁剪过运行库的 `.app`（例如缺了 `os.pyo`、启动就报 `No module named revertable` 的构建）：补这 7 个文件不能修复运行时本身，请换一份完整的构建。
