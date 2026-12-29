# Gundam Battle Royale — translation project

An English fan translation of *Gundam Battle Royale* for PSP. It supports the Japan/Asia disc, ULJS-00083 revision 1.02.

## Contribute

Join the [Retro translation Discord](https://discord.gg/nZBZfTDfCP) to report mistakes or help test missions. Please include your patch version, faction, mission, pilot, emulator or hardware, and a screenshot. For missing subtitles, the speaker and what happened just before the line help us locate the clip.

## Play it

Get [v0.8.0](https://github.com/retro-trans/Gundam-Battle-Royale/releases/tag/v0.8.0) for English menus, campaigns, combat dialogue and movie captions. Back up your saves first. Existing save descriptions update when rewritten. Use PPSSPP or a PSP capable of running an unsigned executable. Physical hardware remains untested.

### Apply

In [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), choose **Automatic**, refresh the catalog, select your original ISO, choose **Latest** and save to a new ISO.

| Platform | Original disc | Full patch |
| --- | --- | --- |
| PSP | Japan/Asia ULJS-00083 v1.02, 686,456,832 bytes | `GBR-en-0.8.0.xdelta` |

For manual installation, put the patch and original ISO in the same folder. Check the input hash before patching.

```powershell
Get-FileHash "Gundam Battle Royale (Japan, Asia).iso"
xdelta3 -d -s "Gundam Battle Royale (Japan, Asia).iso" GBR-en-0.8.0.xdelta GBR-English.iso
Get-FileHash GBR-English.iso
```

| ISO | SHA-256 |
| --- | --- |
| Original | `d04c792c06a55465191e4b81f6a58b0898b44dfed430cf6abd1e5a85aa8dec55` |
| English, 759,433,216 bytes | `44f3748f942b17a59c699c30eae0cc38369dfa0404c7adcd1d9ae578e2b78c4d` |

## Check the translation

Open [the caption guide](work/translation/en/captions/index.html) locally to read the 87 movie cues with approximate times. Compare battle lines with [pilot dialogue](work/translation/en/pilots_voice.txt) and [operator calls](work/translation/en/radio.txt). The [coverage report](docs/coverage.md) identifies untested scenes and timing limits.

## Translate it

Follow the [editing and testing guide](docs/debug_tools.md). Place your verified ISO at `work/output/Gundam Battle Royale (Japan, Asia).iso`. After extraction, edit the English text following the offset in `work/translation/en/campaign.txt`. Preserve placeholders and use `|` for line breaks.

```powershell
python tools/extract.py --write
python tools/translate.py work/translation/en/campaign.txt --write
python tools/strip_jp.py
python tools/build.py --write
python tools/check_captions.py
```

Review accuracy, character voice and readability, then proofread in context. Keep extracted script and bilingual working records local. Commit the English text and generated `*.en.json` files.

## What is here

| Path | Purpose |
| --- | --- |
| [English files](work/translation/en) | Text, graphic labels, dialogue and subtitle timings |
| [Glossary](work/glossary/glossary.en.json) | English names, terms and reference IDs |
| [Screen coordinates](work/ui/screens.json) | In-game text positions at PSP resolution |
| [Tools](tools) | Extraction, rebuilding, checks and emulator testing |
| [Documentation](docs) | Test coverage, tool usage and change history |

## Using these tools

Use Windows, 64-bit Python 3.11, Pillow, Keystone Engine 0.9.2 and locally installed Arial Bold, Arial Italic and Consolas Bold. Install Python dependencies with `python -m pip install Pillow keystone-engine==0.9.2`. A build without `--write` checks the translation first. Run `python tools/captions.py` after changing movie cues. With xdelta3 on PATH or its executable in `GBR_XDELTA`, run `python tools/patch.py work/output/GBR-en-0.8.0.iso` to create and verify a local patch.

## Do not sell this

Supply your own game. Noncommercial forks and further translations are welcome with credit. [License terms](LICENSE.md) cover original code under PolyForm Noncommercial 1.0.0 and translation material under CC BY-NC 4.0.

## Credits

- **pow** leads the Retro Trans project.
- AI assisted translation, editing and proofreading. Local speech recognition and selective listening helped check battle dialogue.
- The project uses PPSSPP, Libretro, xdelta3, Pillow, Keystone, Arial and Consolas. The original game and artwork belong to their respective owners.

## Status

v0.8.0 includes 1,395 executable strings, 842 graphic replacements, save prompts, all 18 movie caption tracks and 2,513 reviewed battle captions. Independent listening checks and full campaign playthroughs remain open. Headless tests covered startup, saves, early Federation missions and Versus. Later campaigns, multiplayer, hardware timing and some credit readings still need review. See the [changelog](docs/CHANGELOG.md).
