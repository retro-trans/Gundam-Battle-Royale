# English build 0.8.0

The source is the Japan/Asia PSP disc ULJS-00083 revision 1.02, SHA-1 d250dff383d7f238c4f7109d1edc67f704e37a8c. Reapplying the local xdelta produced the identical 759,433,216-byte image with SHA-256 44f3748f942b17a59c699c30eae0cc38369dfa0404c7adcd1d9ae578e2b78c4d.

## Text and graphics

The English exports cover 1,395 of 1,546 executable candidates. The remaining 151 comprise 146 binary false positives and five digit or keyboard lookup tables preserved for input. The latter start at offsets 0x140e9c, 0x14abe0, 0x14ac28, 0x14ac94 and 0x14acb8. These figures describe the CP932 extractor's coverage. A separate table, save_ui.txt, handles 20 additional physical locations including UTF-8 utility prompts, slot titles, the EFSF label and progress format strings. Existing save descriptions stay unchanged until rewritten. Keyboard character grids and player-entered names remain as entered.

The English text covers pilot creation, names and biographies, introductions, campaigns, missions, objectives, combat, suits, weapons, tuning, Versus, controls and Gallery. The local glossary records terminology and source IDs. The build checks source hashes, placeholders, pointer targets, byte limits and readback.

The asset inventory includes 12,700 resources, 454 bundles with 9,983 entries and 136 FES 1.29 scripts with ASCII command and voice identifier pools. Of 5,649 GIM textures, 842 changed. Seven rebuilt bundles contain 606 entries matching these filenames. Some bundles use alternate layouts under the same name.

| Bundle | Replacements |
| --- | ---: |
| charamake | 11 |
| fesrat | 33 |
| gallery_mission | 128 |
| gameinit | 203 |
| missionmenu | 96 |
| titlemenu | 42 |
| vsmenu | 98 |

The new EXAM activation notice and sortie restrictions were checked in decoded textures. Headless PPSSPP reached the main menu, character setup and saved Federation campaign selection on 0.1.12. Further visual review is needed for unvisited textures, late campaigns, endings and multiplayer. Check the long mission lines at 0x12ebc0, 0x12cd04 and 0x12dbf8 in context. The local GBR-20261228 playtest report covers earlier routes.

## Movies and voice

All 18 movies have in-game captions. The 87 cues include 28 story pages, 34 tutorial instructions, 24 credit cues and a title caption. English production credits now list surnames while the original credits roll behind them. Some kanji readings remain provisional. See the [offline guide](../work/translation/en/captions/index.html) for SRT files and approximate timings.

The game also draws 280 operator and 2,233 pilot captions. The English review covered all 2,513 records, including 1,392 distinct starting texts. Local speech recognition, context and selective listening informed accuracy checks. The final 158 revised records include restored instructions, corrected speaker intent and timing edits. This was not an independent listening pass on every clip. Longer speech is condensed. Voice captions normally last the estimated clip length plus ten frames at 30 fps, with a 55-frame minimum. Kai’s draw line uses 55 frames. The centered 224-pixel strip holds 28 characters per row. 628 clips use two rows. Overlapping calls replace one another. The bar may temporarily cover interface text, including the dimmed mission objective at launch.

All 2,513 AT3 clips and 18 movie streams match the original disc byte for byte in 0.8.0. The embedded caption tables passed readback. A temporary startup path substitution exercised both Operation Odessa pages and two Tutorial 2 prompts on 0.1.12. Earlier development runs checked Tutorial 1 and cast credits. Other movies and natural late-game transitions remain unverified. The unmodified launch route reached Campaign and restored the existing Federation save.

The GBR-015 playtest includes both factions and Versus. Radio matching assumes aligned ATRAC buffers and writes uncached 16-bit pixels at stride 512. The linear clip lookup and screen writes may affect frame pacing on PSP.

The movie loader records a filename identifier and resets a counter. The display hook counts presented frames at an assumed 30 fps. Dropped frames may shift timing. Opaque panels cover the Japanese text and some scenery. The hook writes uncached 32-bit pixels at stride 512 before presentation. This adds work to the playback thread. Frame pacing and cache behavior on real hardware remain untested.

## PSP compatibility

The modified plaintext PRX occupies one shared extent for BOOT.BIN and EBOOT.BIN. The first load segment gains 288 KiB for English text. The builder moves the second segment and section headers, preserving segment-relative relocations. It appends the executable and FILESET to the disc and updates ISO directory records and volume size. The proportional advance hook affects shared ASCII rendering.

Headless PPSSPP loaded the expanded image. Stock firmware requires a signed executable. Custom firmware, physical PSP memory use, disc reads and rendering remain unverified.
