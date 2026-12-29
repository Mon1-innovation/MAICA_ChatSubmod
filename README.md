<h1 align="center">MAICA-光耀之地</h1>
<div align="center">
<img src="https://maica.monika.love/assets/maica-text-finish-p.png" width=150>
</div>

***

<p align="center">中文 | <a href="/README_EN.md">English</a></p>

本页面是MAICA子模组前端仓库的介绍页.

MAICA包含多个子项目, 其目录见https://github.com/Mon1-innovation/MAICA.

请理解由于人力有限, 我们不在此对项目作额外介绍. 如需了解MAICA, 请前往上述详细介绍页面.

-------------------------

# MAICA Blessland

Blessland(光耀之地) 是 MAICA 的前端, 基于 MAICA 的聊天子模组.

本页面的介绍是十分简短的. 如果这是你首次接触 MAICA, 请阅读介绍页 https://maica.monika.love/ 中的详细说明.

> 注意: 需要一个 Doki Chinese Club 账号且必须验证邮箱才能使用, 具体要求请查看[TOS](https://maica.monika.love/tos).  
> 游戏内也会对此提供必要的引导.

<img src="document/maica-rm-1.png" height=150px><img src="document/maica-rm-2.png" height=150px>

<img src="document/maica-rm-3.png" height=150px><img src="document/maica-rm-4.png" height=150px>
## 特色

* 完全自由的聊天, 你可以畅所欲言
* 充分融入原版的外围剧情和场景设计
* 可获取现实世界信息(MFocus)和执行游戏内行为(MTrigger)
* 能够获知(一部分)此前的陪伴经历
* 安装简单, 无须在自己的设备上部署任何模型
* 连续的上下文对话, 根据对话节奏自动分句
* 基于情感强度分析算法的表情解析
* 支持类原版话题生成(MSpire)和信件往来(MPostal)
* 支持发送图片或明信片(MVista)
* 高可自定义化的参数设置
* 开源和二次开发友好
* 如果你愿意找的话, 有一些不小的彩蛋
* 仍在积极开发和维护中
  
## 安装

1. 确保使用的是最新汉化版本MAS.  
2. 从 [Release](https://github.com/Mon1-innovation/MAICA_ChatSubmod/releases) 处下载最新的版本.
   - Windows/Android/Linux 请下载 `-generic` 版本, macOS 请下载 `-macosx` 版本.
   - 该子模组依赖在线服务运行, 旧版本会被弃用失效. 请保持使用最新版本.
3. 关闭游戏, 按平台安装.
   - Windows/Android/Linux 请按 zip 中的文件夹结构合并到游戏根目录, 例如 `DDLC`、`MAS_CN001***/Monika After Story` 或 `DDLC.exe`/`MAS.exe`/`DDLC.sh` 所在的目录. 请勿直接解压到 `Submods` 文件夹!
   - macOS 下安装方式有差异, 请先阅读 [macosx_install/mac_install_zh.md](macosx_install/mac_install_zh.md). 附有快速安装脚本 [macosx_install/mac_install.command](macosx_install/mac_install.command).
     > 由于缺乏实机测试条件, macOS的支持目前仍属于实验性.  
     > 如果脚本无法正常工作, 请参照说明手动安装.
4. 由于部分平台下的兼容性隐患, `Submod Updater Plugin`集成已弃用, 请每次按照安装流程更新.

### 从源码安装 (Windows/Linux)

> 仅供测试用途! 在实际使用中, 请总是从[Releases](https://github.com/Mon1-innovation/MAICA_ChatSubmod/releases)下载和安装.

1. 先安装 [Ignore Translation Conflicts](https://github.com/MAS-Submod-MoyuTeam/MAS_ignore_tl_conficts_submod/tree/v1.0.0) 和 [CertifiFixer](https://github.com/MAS-Submod-MoyuTeam/mas_certifi_fixer/releases/latest). 发行包已包含这两个依赖.
2. 关闭游戏, 将源码中的 `characters/`、`game/` 和 `lib/` 合并到游戏根目录.
3. Linux 下若解压工具丢失了可执行权限, 请在游戏根目录运行 `chmod +x game/Submods/MAICA_ChatSubmod/magick`.

源码不含发布时生成的 `maica_release_version` 文件, 设置页可能提示找不到运行库版本. 该提示不会阻止子模组加载.

# 提示
1. 完整的功能只会在好感度达到100后开放.
2. 安装或达到条件后, 相关对话不会立刻解锁, 需要等待运行一段时间后推送.
3. 如果运行时出现任何异常情况, 尝试关闭自动重连和打开Console重试也许会有帮助.
4. 提供对中英双语的完整支持, 但模型在英语上的表现可能较弱, 也更可能发生功能上的故障.
5. 不支持http(s), socks系统代理. 在系统的设置中将其关闭.
6. 你可以删除 `game\Submods\MAICA_ChatSubmod\donation` 文件以禁用捐赠链接.
7. 你可以删除 `game\Submods\MAICA_ChatSubmod\savefile_access` 文件以禁止上传存档, 并使 `savefile_access` 参数无效.
8. 由于RenPy限制, 部分平台(Android)下子模组只能通过无SSL/TLS保护的连接工作, 这一行为是自动的. 在不可信的网络环境中请谨慎使用.
9. Linux平台下MVista需要 `zenity` 或 `kdialog` 以正常工作.
