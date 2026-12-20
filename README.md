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
2. 从[Release](https://github.com/Mon1-innovation/MAICA_ChatSubmod/releases)处下载最新的版本.
  > 该子模组依赖在线服务运行, 旧版本会被弃用失效. 请保持使用最新版本.
3. 关闭游戏, 将zip中的文件合并到您的`DDLC`/`MAS_CN001***/Monika After Story`文件夹内, 或者是`DDLC.exe`/`MAS.exe`所在的位置
  > 你不能直接将文件解压至Submods文件夹! 打开压缩包, 并根据文件夹结构合并.
  > macOS 请使用 `-macosx` 包, 并按 [mac_install.md](mac_install.md) 操作: 运行库补丁必须写进 `.app` 内部, 只合并到游戏根目录不会生效.
4. 目前不建议通过`Submod Updater Plugin`更新, 因为该子模组的发行版包含actions生成的内容.

# 提示
1. 完整的功能只会在好感度达到100后开放.
2. 安装或达到条件后, 相关对话不会立刻解锁, 需要等待运行一段时间后推送.
3. 如果运行时出现任何异常情况, 尝试关闭自动重连和打开Console重试也许会有帮助.
4. 提供对中英双语的完整支持, 但模型在英语上的表现可能较弱, 也更可能发生功能上的故障.
5. 不支持http(s), socks系统代理. 在系统的设置中将其关闭.
6. 你可以删除`game\Submods\MAICA_ChatSubmod\donation`文件以禁用捐赠链接.
7. 你可以删除`game\Submods\MAICA_ChatSubmod\savefile_access`文件以禁止上传存档, 并使`savefile_access`参数无效.
8. 在部分设备无法读取根证书时, 子模组会 fallback 到兼容节点以维持可用性. 该节点的传输协议由远端节点列表决定, 可能使用普通 `ws://`/`http://`; 请在不可信网络中谨慎使用并检查当前节点信息.
