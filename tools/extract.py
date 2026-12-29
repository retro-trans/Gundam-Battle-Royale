"""Inventory ULJS-00083 and export local CP932 records with PRX references."""
from archive import BOOT, SIZE, WORK, SHA1, catalog, entries, open_disc, word
from collections import Counter, defaultdict
from hashlib import sha1
import json
import re
import sys

SOURCE_DIR = WORK / "source"
LANG = WORK / "translation/en"
MANIFEST = SOURCE_DIR / "records.json"
JP = re.compile(r"[ぁ-ヿ一-龯Ａ-Ｚａ-ｚ０-９ｦ-ﾟ]")
TOKENS = re.compile(r"%%|%(?:\d+\$)?[-+ 0#]*\d*(?:\.\d+)?[hl]*[diouxXscfpg]|[\r\n\t]|[△○×□→←↑↓]")


def references(boot):
    refs = defaultdict(list)
    for pos in range(0x1bf9c0, 0x2486a8, 8):
        code = word(boot, pos+4)
        if code in (2, 0x102):
            ptr = word(boot, pos) + (0x1501c0 if code == 0x102 else 0xc0)
            refs[word(boot, ptr)+0xc0].append(ptr)
    return refs


def records(boot):
    refs = references(boot)
    # The VS result screen reads fixed-width pilot names directly from .data.
    for pos in range(0x150e08, 0x153538, 0x84):
        raw = boot[pos:pos+32].split(b"\0",1)[0]
        if not raw or len(raw)==32:
            raise ValueError(hex(pos))
        yield dict(id=f"boot:{pos:06x}", offset=pos, category="pilot_name",
                   jp=raw.decode("cp932"), hash=sha1(raw).hexdigest(),
                   refs=[], tokens=[], bytes=32)
    # A float immediately precedes the save prompt in .rodata.
    raw = boot[0x14c9c8:0x14c9d6]
    yield dict(id="boot:14c9c8", offset=0x14c9c8, category="menu",
               jp=raw.decode("cp932"), hash=sha1(raw).hexdigest(),
               refs=refs[0x14c9c8], tokens=[], bytes=len(raw)+1)
    for section, start, end in (("rodata", 0x122600, 0x150190), ("data", 0x1501c0, 0x1bf9b8)):
        for match in re.finditer(rb"[^\x00]+", boot[start:end]):
            raw = match[0]
            try:
                source = raw.decode("cp932")
            except UnicodeDecodeError:
                continue
            if not JP.search(source) or not all(c.isprintable() or c in "\r\n\t" for c in source):
                continue
            pos = start + match.start()
            if pos % 4 and pos not in refs and not 0x19cd3c <= pos < 0x19ce14:
                continue
            if section == "data" and pos not in refs and not 0x19cd3c <= pos < 0x19ce14:
                continue
            if len(source) < 2 and pos not in refs:
                continue
            if 0x1429bc <= pos < 0x142bc8:
                continue
            category = "menu" if 0x14274c <= pos <= 0x142c48 else section
            yield dict(id=f"boot:{pos:06x}", offset=pos, category=category,
                       jp=source, hash=sha1(raw).hexdigest(), refs=refs[pos],
                       tokens=TOKENS.findall(source), bytes=len(raw)+1)


def extract():
    disc = open_disc()
    files, sets = catalog(disc)
    boot = disc[BOOT:BOOT+SIZE]
    rows = list(records(boot))
    bundles = {}
    for name, (_, pos, size) in sets.items():
        bundles[name] = list(entries(disc[pos:pos+size]))
    scripts = {}
    for name, (_, pos, size) in files.items():
        if name.endswith(".fes"):
            data = disc[pos:pos+size]
            if data[:8] != b"FES 1.29":
                raise ValueError(name)
            pool = int.from_bytes(data[18:20], "little")
            scripts[name] = dict(pool=pool, ascii=data[pool:].isascii(), strings=data[pool:].count(0))
    inventory = dict(sha1=SHA1, resources=files, sets=sets, bundles=bundles, scripts=scripts,
                     categories=Counter(r["category"] for r in rows))
    print(inventory["categories"], len(scripts), "FES", sum(len(v) for v in bundles.values()), "entries")
    print("FES non-ASCII", [k for k,v in scripts.items() if not v["ascii"]])
    print("Sample", ascii(next(r for r in rows if r["id"] == "boot:142bec")))
    if "--write" in sys.argv:
        SOURCE_DIR.mkdir(parents=True, exist_ok=True)
        MANIFEST.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf8")
        (SOURCE_DIR / "inventory.json").write_text(json.dumps(inventory, indent=2), encoding="utf8")


if __name__ == "__main__":
    extract()
