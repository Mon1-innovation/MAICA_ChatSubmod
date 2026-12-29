> This document was written by AI

# Installing MAICA ChatSubmod on macOS

[中文](mac_install_zh.md)

This guide covers a working desktop installation of Monika After Story (MAS) on Ren'Py 6.99 with Python 2. The x86_64 build runs on Intel Macs and requires Rosetta 2 on Apple Silicon. The bundled ImageMagick tool requires macOS 10.15 or later.

## Before you start

1. Download `MAICA_ChatSubmod-<version>-macosx.zip` from [Releases](https://github.com/Mon1-innovation/MAICA_ChatSubmod/releases). The source archives and `-generic.zip` lack the Mac image tool.
2. Quit the game and back up the entire app. This guide uses the original name `DDLC.app`. Choose a writable location such as `~/Applications`. Avoid installing on a mounted DMG or read-only volume. MAS and the submod also need to write files while running.
3. Extract the entire ZIP. Keep `game/`, `characters/`, `Contents/` and `macosx_install/` together. Installation overwrites files with matching names and may invalidate an existing app signature.

## Manual installation (recommended)

In Finder, right-click the `DDLC.app` that already contains MAS and select **Show Package Contents**. These two steps work without running the installer script.

1. Open `Contents/Resources/autorun/` inside the app. Confirm that it contains the MAS `game/` folder. Merge the contents of the extracted `game/` and `characters/` folders into their matching folders here. You can hold Option while dragging and choose **Merge**. **If Finder only offers to replace an entire folder, cancel and merge the contents one level at a time.** Keep the existing MAS files and other submods.
2. Open `Contents/MacOS/lib/darwin-x86_64/Lib/` inside the app. Copy the seven Python 2 standard library files from the matching path in the extracted ZIP into that folder.

   ```text
   Cookie.py  Queue.py  _markupbase.py  cgi.py
   hmac.py    htmlentitydefs.py        markupbase.py
   ```

Check that both files below are present.

```text
DDLC.app/Contents/Resources/autorun/game/Submods/MAICA_ChatSubmod/api.rpy
DDLC.app/Contents/MacOS/lib/darwin-x86_64/Lib/Cookie.py
```

If the layout differs, check your game version first. Avoid copying the whole archive into the app or into `autorun/`. Keep these Python 2 files out of Ren'Py 7/8 and Python 3 runtimes.

Some builds keep the game root in `Contents/MacOS/` or alongside the launcher app. The script also checks for `lib/darwin-x86_64/Lib/` and `lib/darwin-x86_64/lib/python2.7/` under both `Contents/MacOS/` and the game root. Use an existing runtime directory.

## Optional installer script

After extracting the ZIP, double-click [mac_install.command](mac_install.command). The script looks for `DDLC.app` by name. If you renamed the app, drag it into Terminal when prompted and press Return. Check that the target contains MAS, then type `y` and press Return. Pressing Return alone cancels the final confirmation.

You can also specify the app from the extracted directory.

```bash
./macosx_install/mac_install.command --app "$HOME/Applications/DDLC.app"
```

| Option | Effect |
| --- | --- |
| `--app PATH` | Select the app and skip automatic detection |
| `--game PATH` | Specify the game root containing `game/` |
| `--shim-only` | Install only the seven Python 2 files |
| `--yes` | Skip installation confirmation without enabling signing |
| `--no-resign` | Leave the existing signature in place (default). It may become invalid |
| `--resign` | Advanced option. Replace the app signature and verify it locally. This cannot restore the developer identity or notarization or guarantee that macOS will allow the app to launch |
| `--help` | Show help |

Leave signing off for a normal installation. If you explicitly request signing and the signing or verification step fails, the script reports an error and exits. The files have already been copied, so keep your backup.

## If macOS blocks the script

macOS has no direct equivalent of PowerShell's execution policy. File permissions and Gatekeeper checks are separate.

- **“Damaged” alert or `zsh: killed`**. Stop running the script and keep the alert and Terminal output. If the ZIP's SHA-256 matches the release, you can use the manual steps above on a backup copy. Stop installation if the checksum differs or macOS warns of malware. Keep Gatekeeper enabled and leave the app's extended attributes intact.
- **Unidentified developer warning only**. After verifying the source and file integrity, check **System Settings → Privacy & Security → Security**. macOS may offer **Open Anyway** for the individual file. You can also install manually. See [Apple's guidance](https://support.apple.com/en-us/102445).
- **`permission denied` only**. From the extracted directory, check `ls -l macosx_install/mac_install.command`. If the execute bit is missing, restore it with `chmod u+x macosx_install/mac_install.command`. This changes file permissions only.

To verify the SHA-256, type `shasum -a 256` followed by a space in Terminal, drag the downloaded ZIP into the window and press Return. Compare the 64 hexadecimal digits with the digest for that release's `-macosx.zip` on GitHub.

## After installation and updates

- Launch MAS and look for MAICA Blessland in Submods settings. Mac defaults to provider 1 (HTTPS/WSS). The first upgrade from an older version switches provider 2 to provider 1.
- If only image previews are missing, check that `game/Submods/MAICA_ChatSubmod/macosx/magick` exists and is executable. If only the execute bit is missing, run `chmod u+x game/Submods/MAICA_ChatSubmod/macosx/magick` from the game root. If macOS blocks the tool, record the alert and report it.
- To update, quit the game, back up the app and repeat the installation with the new Mac ZIP. Restore your backup if the app stops launching or you need to roll back. When reporting a problem, include your macOS version, processor, MAS version and exact error. Redact personal paths and tokens.
- To uninstall, back up any exports and cached images you want to keep. Quit the game and remove `game/Submods/MAICA_ChatSubmod/` from the game root to disable the submod. For a full rollback, use your pre-installation backup to avoid removing dependencies shared by other submods.
