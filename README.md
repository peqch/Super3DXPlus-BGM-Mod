# Custom BGM for Super3DX+

Custom BGM is an unofficial mod for [Super3DX+](https://github.com/smolderyguest/Super3DXPlus) that adds four soundtracks, **WMMT4**, **WMMT5**, **WMMT6** and **CUSTOM**, to the in-game BGM selection. Each one plays music files that you supply. The three original soundtracks are not changed.

**[Download the latest release](../../releases/latest)**

> [!IMPORTANT]
> No music or game files are included. You need your own working copy of Super3DX+ and your own songs.

## Features

- **WMMT4:** a soundtrack for the 17 race songs of Wangan Midnight Maximum Tune 4.
- **WMMT5:** a soundtrack for the 16 race songs of Wangan Midnight Maximum Tune 5, 5DX and 5DX+.
- **WMMT6:** a soundtrack for the 27 race songs of the Wangan Midnight Maximum Tune 6 series (6, 6R, 6RR and 6RR+).
- **CUSTOM:** a soundtrack for up to 28 songs of your choice.
- A sliding BGM row in the METER / BGM menu that shows three soundtracks at a time.
- Entry and select songs of your choice for the MENU MUSIC option.
- Logos for WMMT4, WMMT5 and WMMT6, and a CUSTOM label that you can change to a picture or your own text.
- A graphical installer for installing the mod, adding songs and removing the mod.
- Automatic conversion, volume leveling and silence trimming for added songs.
- An optional smooth loop for songs that fade out.

## Requirements

- Windows.
- Super3DX+, already built with its `setup.bat` and working.
- The Super3DX+ source folder that built your game. The installer uses it to rebuild `super3dx.exe`.

Python, ffmpeg and the compiler come from the Super3DX+ setup.

## Installation

1. In the game, back up your save with **Gameplay > Save Data > Export**, then close the game.
2. Download the mod's zip file from the [latest release](../../releases/latest).
3. Extract the whole zip to a new folder.
4. Double-click `Custom BGM.bat`.
5. Check the two folders at the top of the window. If one is missing or wrong, click **Choose**.
   - **Super3DX+ folder:** contains `setup.bat`.
   - **Your built game:** contains `super3dx.exe` and a `data` folder.
6. Click **1. Install the mod** and wait for `DONE. The mod is in.` This can take a few minutes.

To upgrade from an earlier version of the mod, follow the same steps. Songs you have already added are kept.

## Adding songs

1. Rename your files before adding them. The file name becomes the title shown in the game.
2. Click **2. Add CUSTOM songs**, **3. Add WMMT4 songs**, **4. Add WMMT5 songs** or **5. Add WMMT6 songs**.
3. Select one or more files and wait for the `DONE` message.
4. Restart the game.

| Topic | Details |
| --- | --- |
| Formats | MP3, FLAC, WAV, M4A, AAC, OGG, Opus and WMA |
| Order | Start file names with `01`, `02`, `03` and so on. The number is not shown in the game. |
| Titles | Use English letters. Unsupported characters are removed. |
| Looping | Songs repeat automatically. Select **Smooth loop** before adding songs that fade out. |
| Removing a song | Click the **Open folder** button next to the soundtrack, delete the file and restart the game. |

### Entry and select songs

Each added soundtrack can also have its own menu music: an ENTRY song, which plays from the start up to the car select, and a SELECT song, which plays from the mode select on.

1. Click **6. Add entry and select songs**.
2. Next to a soundtrack, click **ENTRY** or **SELECT** and choose a song. Repeat from step 1 for each song you want to add.
3. Restart the game.
4. Open **OPTION > VOLUME > MUSIC**.
5. On the MENU MUSIC row, press right past the game's own choices to your soundtrack.

A soundtrack appears in this row once it has an entry or select song. If it has only one, that song plays in both places.

### Changing the CUSTOM logo

1. Click **Change CUSTOM logo**.
2. Click **Choose a picture**, or type up to 20 letters and click **Use this text**.
3. Restart the game.

To undo the change, click **Go back to the word CUSTOM** in the same window. You do not need to install the mod again.

### Folders and logos

Each soundtrack has its own folder inside the built game:

| Soundtrack | Folder |
| --- | --- |
| WMMT4 | `mods\music-wmmt4` |
| WMMT5 | `mods\music-wmmt5` |
| WMMT6 | `mods\music-wmmt6` |
| CUSTOM | `mods\music` |

To change the WMMT4, WMMT5 or WMMT6 logo, replace `logo.png` in that folder and restart the game.

A folder can also hold a `logo-wide.png`, which is shown beside the song name in place of `logo.png`. WMMT5 and WMMT6 include one, so replace both files to change their logos everywhere.

## Selecting a soundtrack

1. Start the game and choose your car.
2. On the card screen, open **METER / BGM**.
3. Move down to the BGM row and press right, past the original soundtracks. The order is WMMT4, WMMT5, WMMT6, then CUSTOM.
4. On the morning / night screen, press the view button to change songs.

A soundtrack appears in METER / BGM only after it has at least one song.

## Online play

The game sends only the number of the selected song, not the music itself. To hear the same track, every player needs this mod and the same songs in the same order. Players without them hear a different song, or none.

## Updating Super3DX+

Remove the mod before you update. Your songs are kept.

1. Close the game, click **Remove the mod** in the Custom BGM window and wait for `DONE. The mod is out.`
2. Run `setup.bat` in the Super3DX+ folder and let it update.
3. Click **1. Install the mod** again.

## Uninstalling

Close the game and click **Remove the mod**. This rebuilds the game without the mod. Your saves and songs are kept.

## Troubleshooting

| Problem | Solution |
| --- | --- |
| "This Super3DX+ folder has not built a game yet" | Click **Choose** and select the Super3DX+ folder that built your game. If you have only one, run its `setup.bat` first. |
| "Run setup.bat in your Super3DX+ folder once" | The game and the source folder do not match, or a required tool is missing. Run `setup.bat`, let it finish and try again. |
| "This version of Super3DX+ is too different" | Nothing was changed. Check for a newer release of this mod. |
| "The game could not be built" | Your source code was restored and your game was not changed. Open an issue and include the full text from the window. |
| A soundtrack is missing from METER / BGM | Add at least one song to it, then restart the game. |
| A soundtrack is missing from MENU MUSIC | Add an entry or select song to it, then restart the game. |

## How it works

The installer edits the source code in your own Super3DX+ folder, rebuilds `super3dx.exe` and copies it into your built game. It also creates the song folders under `mods`. It does not modify your game data or saves. If the build fails, the source code is restored.

| File | Purpose |
| --- | --- |
| `Custom BGM.bat` | Opens the installer |
| `files/custom_bgm.py` | The installer and the current source code changes |
| `files/old_versions.py` | Earlier changes, used for upgrades and removal |
| `files/wmmt4_logo.png` | The WMMT4 logo |
| `files/wmmt5_logo.png`, `files/wmmt5_logo_wide.png` | The WMMT5 logos |
| `files/wmmt6_logo.png`, `files/wmmt6_logo_wide.png` | The WMMT6 logos |
| `files/LICENSE-Super3DXPlus.txt` | The Super3DX+ license |

## Credits and legal

- This mod contains code based on [Super3DX+](https://github.com/smolderyguest/Super3DXPlus), Copyright (c) 2026 smolderyguest and Allannn-sudo, used under the [MIT License](files/LICENSE-Super3DXPlus.txt).
- This is a fan project. It is not affiliated with or endorsed by the Super3DX+ project or the owners of Wangan Midnight Maximum Tune.
- Game names, logos and other trademarks belong to their respective owners.
- Please do not share built copies of the game or copyrighted music through this repository.
