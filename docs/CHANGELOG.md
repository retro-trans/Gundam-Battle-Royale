# Changelog

## 0.8.0
- Disabled xdelta application headers to keep local file paths out of distributed patches.
- Packaged the first English release for ULJS-00083 v1.02. The game content matches 0.1.17. The patch uses the original ISO as its source.

## 0.1.17
- Improved spacing for narrow letters in mission descriptions. Clarified the scouts' objective and matched Pata to the map label.
- Checked the campaign menu, save loading, both mission descriptions and both briefings in muted headless PPSSPP.

## 0.1.16
- Translated the PSP save title, pilot and system descriptions, progress fields, Memory Stick warnings and confirmations. Existing save slots retain their old metadata until saved again.
- Shortened Kai's draw line and its display time to clear the Versus scoreboard. Replayed Duel in the Ruins from boot and verified the results and tune points.
- Added support for installing the local PPSSPP assets under system/PPSSPP so the headless save utility displays its text. Tested saving to a second slot and loading it after shutdown.

## 0.1.15
- Reviewed the 2,513 radio and pilot subtitles, corrected 157 records and rechecked ambiguous clips against the disc audio. Added balanced two-line wrapping to keep the radar and weapons visible.
- Added production surnames to the credit captions. Some readings are provisional.
- Tested Scouts in the Sand, Western Patrol, Duel in the Ruins, menu branches and the credit preview. Tracked the results overlay and save utility in the local GBR-015 playtest report.

## 0.1.14
- Added English captions for the remaining 2,105 pilot clips, bringing coverage to 2,513 recordings across the operator and pilot archives. These are first-pass translations with selective listening checks.
- Added checks for complete ID coverage, duplicate keys, character limits, embedded tables and unchanged movie and voice data. Updated the offline movie guide.

## 0.1.13
- Added the in-game radio caption renderer and the first 408 voice captions. Added a title cue to bring movie coverage to 18 streams.
- Tested a Federation launch and the operator and pilot introductions in muted headless PPSSPP. Increased the executable expansion to 288 KiB.

## 0.1.12
- Added runtime English subtitles for 14 campaign movies, both tutorials and cast and production credits. Verified all 18 movie streams against the original disc.
- Added a temporary movie preview launcher, updated the offline guide and checked the patch round trip, cold boot, saved campaign and selected movie scenes.

## 0.1.11 - 2026-12-28
- Added 25 texture edits for EXAM activation, sortie and pilot restrictions, combat alerts and battle results.
- Translated 28 campaign movie pages and 34 tutorial instructions. Exported an offline English guide and 16 separate subtitle files.
- Kept original PMF streams in the playable image after a headless PPSSPP test showed corruption in the re-encoded video.
- Verified the xdelta round trip, cold boot and Federation save load.

## 0.1.10 - 2026-12-28
- Corrected the portrait rank to Cpl. Rechecked briefing, tuning, War Record, save loading and the Scouts in the Sand retry route.
- Verified the xdelta round trip. The build contains 1,395 English executable records and 817 changed textures.

## 0.1.9 - 2026-12-28
- Updated Gallery and War Record labels. Rechecked overall, mission, unit and Versus statistics.

## 0.1.8 - 2026-12-28
- Corrected Versus rules, match settings and results, including the winner display. Replayed Desert Duel.

## 0.1.7 - 2026-12-28
- Corrected briefing map and time labels, tuning, weapon headings and control layouts. Rechecked the Pata briefing and Options.

## 0.1.6 - 2026-12-28
- Updated the keyboard tabs, pause help and skill results. Removed duplicate mission subtitles.
- Cleared Western Patrol on the Zeon branch and tested a full Versus match.

## 0.1.5 - 2026-12-28
- Revised campaign cards, tuning instructions and save help. Loaded the Federation save and tested container delivery at Pata.

## 0.1.4 - 2026-12-28
- Expanded English coverage across the campaign, combat and menus. Added texture replacement and bundle rebuilding for image-based labels.
- Cleared Scouts in the Sand and saved the unlocked Pata mission.

## 0.1.3 - 2026-12-28
- Expanded the executable translation pool and added offset-keyed English imports. Extended coverage to campaign selection and mission setup.
- Started a headless playtest with an isolated memory stick and a numbered screenshot archive.

## 0.1.2 - 2026-12-28
- Added 32 English records for pilot creation, confirmations and both introductions. Total 53.
- Added a headless PPSSPP frontend with software rendering, muted audio, scripted buttons, screenshots and savestates.
- Verified the local patch against a clean ISO and played through the Federation introduction to campaign selection.

## 0.1.1 - 2026-12-28
- Added disc inventory, CP932 extraction, PRX pointer checks, an English-only export and a fixed-size rebuild.
- Relocated 14 menu descriptions and added a proportional ASCII advance table. Translated 21 menu records.
- Checked the title and menu in PPSSPP and verified xdelta reconstruction.

## 0.1.0 - 2026-12-28
- Project initialized from retro-trans/Elminage-II guides: BASE_RULES.md, AGENTS.md, debug_tools_guide.md.
- Identified disc: Gundam Battle Royale (Japan, Asia) [ULJS-00083], PSP.
- Verified ISO: UMD_DATA.BIN serial ULJS-00083, disc version 1.02; size 686,456,832 bytes.
- Recorded hashes: MD5 cd0d2ea4b4b40790c814e89916a43ab8 / SHA1 d250dff383d7f238c4f7109d1edc67f704e37a8c / CRC32 efeed69a.
- ISO and original Redump zip kept in work/output/.

