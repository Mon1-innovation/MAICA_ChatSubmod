<h1 align="center">MAICA-Blessland</h1>
<div align="center">
<img src="https://maica.monika.love/assets/maica-text-finish-p.png" width=150>
</div>

***

<p align="center"><a href="/README.md">中文</a> | English</p>

This is the introduction page of MAICA Submod frontend.

MAICA contains multiple subprojects, find menu at https://github.com/Mon1-innovation/MAICA.

Please pardon for not putting an full instruction here, since it's too complicated. To know more about MAICA, navigate to instruction pages mentioned above.

-------------------------

# MAICA Blessland

Blessland is the Submod frontend of MAICA, a LLM project specially designed for Monika.

This repository introduction is very brief. If this is your first contact with MAICA, consider navigating to the introduction page at https://maica.monika.love/.

> Notice: You'll need an Doki Chinese Club account with Email verified, refer to [TOS](https://maica.monika.love/tos).  
> Necessary instructions are provided in game too.

<img src="document/maica-rmen-1.png" height=150px><img src="document/maica-rmen-2.png" height=150px>

<img src="document/maica-rmen-3.png" height=150px><img src="document/maica-rmen-4.png" height=150px>
## Features

* Chat freely beyond MAS's native limits
* Carefully designed guidance, conversations and scenes
* Could acquire real world information(MFocus) and emit in-game actions(MTrigger)
* Could recall (part of) previous experiences of MAS
* Easy to go, no need to deploy any LLM stuff on your device
* Continuous and fluent chatting experience with automatic sentence breaks
* Expression parsing based on emotion and strength analyzation
* Topic generation(MSpire) and mail reading & writing(MPostal) functions offered
* Supports sending images or MMS(MVista)
* Highly customizable options and parameters
* Open sourced, developers and users friendly
* Some easter eggs if you're interested in
* Still under active development and maintaince
  
## Installation

1. Use the latest version of MAS.
2. Download the latest version from [Releases](https://github.com/Mon1-innovation/MAICA_ChatSubmod/releases).
   - Choose `-generic` for Windows/Android/Linux, and `-macosx` for macOS.
   - This submod depends on online service to function. Keep up to date since older versions can be deprecated.
3. Quit the game and follow the instructions for your platform.
   - On Windows/Android/Linux, merge the folders in the ZIP into the game directory, such as `DDLC`, `Monika After Story`, or the folder containing `DDLC.exe`, `MAS.exe`, or `DDLC.sh`. Do NOT extract the ZIP directly into `Submods`!
   - On macOS there's difference in procedure. Read [macosx_install/mac_install_en.md](macosx_install/mac_install_en.md) before installing. We also provide a installing script [macosx_install/mac_install.command](macosx_install/mac_install.command).
     > macOS support is still experimental due to lack of realworld testing.  
     > If the script does not work, follow the manual installing guidance.
4. `Submod Updater Plugin` integration was deprecated due to potentian cross-platform compatibility issues. Repeat installation procedure to update.

### Installing from source on Windows or Linux

> For developers ONLY! Always install from [Releases](https://github.com/Mon1-innovation/MAICA_ChatSubmod/releases) unless you know what you're doing.

1. Install [Ignore Translation Conflicts](https://github.com/MAS-Submod-MoyuTeam/MAS_ignore_tl_conficts_submod/tree/v1.0.0) and [CertifiFixer](https://github.com/MAS-Submod-MoyuTeam/mas_certifi_fixer/releases/latest). Release ZIPs already include both dependencies.
2. Quit the game and merge `characters/`, `game/`, and `lib/` from the source tree into the game directory.
3. If your extractor drops executable permissions on Linux, run `chmod +x game/Submods/MAICA_ChatSubmod/magick` from the game directory.

The release workflow generates `maica_release_version`, so the settings screen may warn that the library version is missing when you install from source. This warning does not prevent the submod from loading.

# Tips
1. Full functions will only be avaliable after affection reaches 100.
2. Unlocking events adds them to a waiting list, which means they won't be immediately triggered. Just play and wait.
3. For troubleshooting, turning off 'Auto reconnect' and turning on 'Console' may help. Reconnect on options' change to take effect.
4. English/Chinese are fully supported, but expect performance reduction and higher possibility of functional issues using English.
5. Does not support system http(s)/socks proxy. Turn it off.
6. You can delete `game\Submods\MAICA_ChatSubmod\donation` to hide donation link.
7. You can delete `game\Submods\MAICA_ChatSubmod\savefile_access` to prevent savefile uploading and neutralize `savefile_access`.
8. SSL/TLS may not be supported on some platforms (Android) due to RenPy limitations. Use with caution in untrusted network environments.
9. `zenity` or `kdialog` is required for MVista to function on Linux.
