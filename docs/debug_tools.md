# ULJS-00083 v1.02

Build 0.1.12 uses Keystone for the PSP display hook. Install it with `uv pip install --target work/source/asm keystone-engine==0.9.2`. The glyph table uses Windows Consolas Bold. After editing movies.txt, tutorials.txt or credits.txt run `python tools/captions.py` and rebuild. The experimental PMF encoder is excluded from the build.

```powershell
python tools/preview_movie.py efsf01 logo 1270 shot=v012_odessa 1040 shot=v012_odessa2
python tools/preview_movie.py op2 logo 1530 shot=v012_op2 480 shot=v012_op2b
```

Preview uses a disposable ISO copy with the startup filename replaced. Module offsets 0xcc72c and 0xcd6f8 retain the original JAL relocations. The hooks tail-call the original import stubs. Use the matching ISO version for each checkpoint.

Use 64-bit Python with Pillow. Run from the project root. The headless frontend uses the PPSSPP libretro core with software video, 480 × 272 output and discarded audio. Its private memory stick is under work/emulator/headless/save. The setup script checks the installed DLL against the tested SHA-256. The upstream nightly URL may change builds.

```powershell
python tools/setup_headless.py
python tools/headless.py work/output/GBR-en-0.8.0.iso campaign shot=campaign down 50 shot=versus
python tools/headless.py work/output/GBR-en-0.8.0.iso campaign circle 50 circle 90 shot=force circle 60 circle 80 circle 80 shot=type
```

The campaign command waits for the menu border and help bar. Numbers advance frames. Button names hold input for eight frames and release for eight. Screenshots go to work/ui. Use save=NAME and load=NAME with the same build. Allow startup before loading a state.

```powershell
$env:GBR_PROFILE = "work/playtests/GBR-20261228/profile"
python tools/headless.py work/output/GBR-en-0.1.10.iso 400 load=v0110_finish3 450 shot=rank circle 120 shot=next
```

Local states under work/emulator/states include v011_campaign, v012_type (title animation), v012_setup (Newtype choice), v012_name (empty name warning), v012_intro (Federation introduction), v012_mission (campaign selection) and v012_campaign (main menu). These are emulator states, separate from ordinary game saves.

The optional Windows debugger requires websockets, psutil and pywin32. The portable PPSSPP instance uses GBR_DEBUG_PORT, default 54223. Use tools/debug.py with start IMAGE, shot LABEL, press BUTTON, CPU or memory debugger events with JSON arguments, and stop. For the Campaign explanation, the original text starts at BOOT.BIN 0x142bec, runtime 0x08946b2c with base 0x08804000. The game copies it to 0x0899e298 when the selection changes. The advance calculation is at module offset 0x6bd1c. Read-only tracing confirmed the copy at 0x0891b48c. Use the project instance only. Savestate internals, safe hot reload and arbitrary scene previews remain open.

```powershell
python tools/build.py
python tools/build.py --write
python tools/patch.py work/output/GBR-en-0.1.10.iso
```

For a text edit, run `python tools/translate.py work/translation/en/campaign.txt` to validate the batch. Add `--write` to regenerate its local JSON, then run `python tools/strip_jp.py` to export English-only records. Use a new version in tools/build.py before building a changed image. The patch tool verifies an existing delta or creates one when absent.

The builder reads the English-only JSON and labels.txt, verifies source hashes, tokens, pointer targets and byte bounds, and checks the shared executable extent and rebuilt archive after writing. Source text is local under work/source. See work/ui/screens.json for screen locations. Use a fresh GBR_PROFILE for experiments that may change save data.

## Voice and movie checks

Run `python tools/captions.py` after movie text changes. Build with `python tools/build.py --write` and run `python tools/check_captions.py`. This checks original media and embedded tables for the current version. The game reads the embedded data directly. No external player or SRT loader is needed.

Pilot captions in work/translation/en/pilots_voice.txt use the AT3 basename followed by a space and one or two rows of at most 28 printable ASCII characters each, separated by a space. In radio.txt, a three-digit ID maps to both operators. Separate Federation and Zeon variants with a vertical bar. Keep transcripts local. The optional voice_review.py helper uses local faster-whisper models, PyAV and NumPy. Transcriptions need listening checks, especially on short cries and names.

At module offsets 0x863ac and 0x102f9c, radio.py intercepts ATRAC initialization and display submission. Watch 0x170300 relative to the loaded module for caption pointer, remaining presentations and the clip ID. A new match replaces the previous line. Check normal launches with fresh states for each build. Loading earlier states can restore outdated code and tables.


## 0.1.16 headless regression

Run `python tools/setup_headless.py --install-assets` with the local PPSSPP distribution in work/emulator/ppsspp. The core needs the assets under system/PPSSPP, including flash0/font. The two atlas files alone leave utility dialogs blank. GBR_SYSTEM can point at a separate parent of PPSSPP for tests. The frontend discards audio.

For the 0.1.16 draw replay use a fresh profile and copy R.txt to a new run with the same lane name. Start `python tools/play_session.py RUN R` from the workspace. The queue runs one newline-delimited sequence at a time and exits on quit or after twenty idle minutes. Checkpoint names start with p15 and the lane letter. Reusing a lane overwrites these scratch states and UI captures. The numbered gallery is independent. F, Z, V and M were recorded on 0.1.15. R and S are 0.1.16. Never cross-load states between versions.
