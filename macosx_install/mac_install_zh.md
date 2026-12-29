> 这篇文档由AI编写

# 在 macOS 上安装 MAICA ChatSubmod

[English](mac_install_en.md)

适用于已能正常启动的桌面版 Monika After Story (MAS)，使用 Ren'Py 6.99 和 Python 2。Intel Mac 可直接使用，Apple Silicon 上的 x86_64 版本需要 Rosetta 2。随包提供的 ImageMagick 最低支持 macOS 10.15。

## 准备

1. 从 [Releases](https://github.com/Mon1-innovation/MAICA_ChatSubmod/releases) 下载 `MAICA_ChatSubmod-<版本>-macosx.zip`。源码包和 `-generic.zip` 均缺少 Mac 版图片工具。
2. 退出游戏，备份整个应用。下文以官方名称 `DDLC.app` 为例。使用本机可写的位置，如 `~/Applications`。请勿直接在 DMG 或只读卷中安装。MAS 和子模组运行时也需要写入文件。
3. 完整解压，保持 `game/`、`characters/`、`Contents/` 和 `macosx_install/` 在同一目录。安装会覆盖同名文件，也可能使应用原有的签名失效。

## 手动安装（推荐）

在访达中右键点击已安装 MAS 的 `DDLC.app`，选择「显示包内容」。分别完成下面两步，无需运行安装脚本。

1. 打开应用内的 `Contents/Resources/autorun/`，确认其中已有 MAS 的 `game/`。把解压得到的 `game/` 和 `characters/` 的内容分别合并到这里的同名文件夹中。可按住 Option 拖入并选择「合并」。**如果访达只提供「替换」整个文件夹的选项，请取消，打开两边的文件夹逐层合并。** 保留原有 MAS 文件和其他子模组。
2. 打开应用内的 `Contents/MacOS/lib/darwin-x86_64/Lib/`。将解压目录下相同路径里的 7 个 Python 2 标准库补丁复制进去。

   ```text
   Cookie.py  Queue.py  _markupbase.py  cgi.py
   hmac.py    htmlentitydefs.py        markupbase.py
   ```

最终应能找到以下两个文件。

```text
DDLC.app/Contents/Resources/autorun/game/Submods/MAICA_ChatSubmod/api.rpy
DDLC.app/Contents/MacOS/lib/darwin-x86_64/Lib/Cookie.py
```

若目录不符，请先确认游戏版本。不要把整个 ZIP 拖进应用或 `autorun/`，也不要把这些 Python 2 文件放进 Ren'Py 7/8 或 Python 3 的运行库。

如果使用的是启动器和游戏目录分开的构建，游戏根目录可能在 `Contents/MacOS/` 或与应用并排。脚本也会检查应用和游戏根目录下的 `lib/darwin-x86_64/Lib/` 和 `lib/darwin-x86_64/lib/python2.7/`。只使用已有的运行库目录。

## 可选安装脚本

完整解压后可双击 [mac_install.command](mac_install.command)。脚本只自动查找 `DDLC.app`。如果应用已改名，可按提示将它拖进终端窗口并回车。确认目标是已安装 MAS 的副本后，输入 `y` 并回车。直接回车会取消最后的安装确认。

也可以从解压目录指定应用。

```bash
./macosx_install/mac_install.command --app "$HOME/Applications/DDLC.app"
```

| 参数 | 用途 |
| --- | --- |
| `--app PATH` | 指定应用，跳过自动查找 |
| `--game PATH` | 指定包含 `game/` 的游戏根目录 |
| `--shim-only` | 只安装 7 个运行库补丁 |
| `--yes` | 跳过安装确认，不启用重签 |
| `--no-resign` | 保留现有签名文件（默认），签名仍可能失效 |
| `--resign` | 高级选项。替换应用的签名并做本地验证。无法恢复开发者身份和公证，也不保证系统允许启动 |
| `--help` | 显示帮助 |

普通安装无需重签。若请求了重签，签名或验证失败时脚本会报错退出。此时文件已复制，请保留备份。

## macOS 阻止打开脚本时

macOS 没有直接对应 PowerShell 执行策略的开关。文件的执行权限和 Gatekeeper 的安全检查是两件事。

- **提示「已损坏」或终端显示 `zsh: killed`**。停止执行脚本，保留弹窗和终端输出。核对 ZIP 的 SHA-256 与发布页一致后，可以在备份副本上按上文手动安装。如果校验不符或系统提示恶意软件，请停止安装。不要关闭 Gatekeeper 或递归清除应用的扩展属性。
- **仅提示无法验证开发者**。确认来源和文件完整性后，可在「系统设置 → 隐私与安全性 → 安全性」查看本次拦截。系统可能针对该文件提供「仍要打开」选项。也可以直接采用手动安装。详见 [Apple 官方说明](https://support.apple.com/zh-cn/102445)。
- **仅提示 `permission denied`**。在解压目录用 `ls -l macosx_install/mac_install.command` 检查权限。如果缺少执行位，可用 `chmod u+x macosx_install/mac_install.command` 恢复。此操作仅更改文件权限。

核对 SHA-256 时，在终端输入 `shasum -a 256` 和一个空格，将下载的 ZIP 拖进窗口并回车。把输出的 64 位十六进制值与 GitHub 上该版本 `-macosx.zip` 的摘要比对。

## 安装后和更新

- 启动 MAS，在子模组设置中检查 MAICA Blessland。Mac 默认使用 1 号节点 (HTTPS/WSS)。首次从旧版升级时，原有的 2 号节点会切换为 1 号。
- 如果只有图片预览缺失，请检查 `game/Submods/MAICA_ChatSubmod/macosx/magick` 是否存在并可执行。若仅缺少执行位，可在游戏根目录执行 `chmod u+x game/Submods/MAICA_ChatSubmod/macosx/magick`。若系统拦截该工具，请记录提示并反馈。
- 更新时关闭游戏，备份应用，使用新版本的 Mac 包重复上述步骤。若应用无法启动或需要回滚，请恢复备份。反馈问题时请附上 macOS 版本、芯片类型、MAS 版本和完整报错，并隐去个人路径和令牌。
- 卸载前请先备份需要保留的导出文件和图片缓存。退出游戏后，移除游戏根目录下的 `game/Submods/MAICA_ChatSubmod/` 即可停用子模组。如需完整还原，使用安装前的应用备份，避免误删其他子模组共用的依赖。
