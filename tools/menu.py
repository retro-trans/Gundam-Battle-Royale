"""Reviewed menu strings, keyed by original BOOT.BIN offset."""
from extract import LANG, MANIFEST
import json
import sys

ENGLISH = {
    0x14274c: "Start a new campaign.",
    0x142778: "Resume your campaign.",
    0x1427a8: "Fight the CPU.",
    0x1427c0: "Battle over a network.",
    0x1427dc: "View unlocked units.",
    0x142804: "View guest pilot profiles.",
    0x142834: "View loading screens.",
    0x142854: "View your record.",
    0x142868: "Play music and movies.",
    0x142898: "Set music volume.",
    0x1428b0: "Set voice volume.",
    0x1428cc: "Set sound effects volume.",
    0x1428e4: "Change battle controls.",
    0x142904: "System data failed to load.\nTry again?",
    0x142988: "Set as wallpaper?",
    0x1429a0: "Remove wallpaper?",
    0x142bc8: "Load your\npilot data?",
    0x142bec: "Play through the campaign.",
    0x142c10: "Play a versus match.",
    0x142c2c: "Change game settings.",
    0x142c48: "Browse the gallery.",
    0x14b35c: "Low starting stats, but you improve quickly.\nYou can pilot Newtype-only mobile suits.",
    0x14b3bc: "High starting stats, but you improve slowly.\nIt's hard to match a seasoned Newtype.",
    0x14b41c: "UC 0079. Zeon fought the Earth Federation for independence.",
    0x14b460: "Challenging the vast Federation forces seemed reckless, but",
    0x14b4a0: "Minovsky particles rendered electronic warfare useless.",
    0x14b4dc: "Zeon fielded humanoid weapons built for this war: mobile suits.",
    0x14b520: "Federation warships sank, helpless.",
    0x14b554: "Zeon hoped its mobile suits would win a quick victory, but",
    0x14b59c: "its colony drop failed to destroy Jaburo, the Federation's HQ.",
    0x14b5e4: "The war dragged on. The Federation launched Project V to counter Zeon's MS.",
    0x14b630: "After the RX prototypes, it finally mass-produced MS.",
    0x14b66c: "Now you're a rookie pilot in a combat-ready MS.",
    0x14b6a8: "Will you survive...?",
    0x14b6d0: "Zeon's victories took the Federation by surprise.",
    0x14b70c: "But the colony drop failed to destroy Jaburo, the Federation's HQ.",
    0x14b754: "Zeon's hopes for a quick victory faded. The war dragged on.",
    0x14b7a0: "Battered early on, the Federation still lagged far behind Zeon,",
    0x14b7ec: "but it rebuilt its forces and developed advanced MS.",
    0x14b82c: "The stalemate is about to break. As the tide turns,",
    0x14b86c: "you land on Earth as a Zeon pilot.",
    0x14b89c: "Skip",
    0x14b8ac: "Enter your name.",
    0x14b8c8: "Delete",
    0x14b8d4: "Move",
    0x14b920: "Choose your pilot's faction.",
    0x14b944: "Choose your pilot type.",
    0x14b968: "Choose your pilot.",
    0x14b984: "Enter your pilot's name.",
    0x14b9a4: "Start the game.",
    0x14b9bc: "Return to the title.",
    0x14b9f0: "Return to the title?\nAre you sure?",
    0x14ba1c: "Start the game?\nAre you sure?",
}


if __name__ == "__main__":
    rows = [dict(row, en=ENGLISH[row["offset"]]) for row in json.loads(MANIFEST.read_text("utf8"))
            if row["offset"] in ENGLISH]
    if len(rows) != len(ENGLISH):
        raise ValueError("Missing source")
    for row in rows:
        print(row["id"], row["en"])
    if "--write" in sys.argv:
        (LANG / "menu.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False), "utf8")
