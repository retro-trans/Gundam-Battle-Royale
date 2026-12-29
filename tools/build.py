"""Expand the PRX text pool and rebuild the PSP disc and asset archive."""
from archive import BOOT, EBOOT, SIZE, SOURCE, WORK, open_disc, put, word
from extract import LANG, records, TOKENS
import json
import shutil
import struct
import sys

VERSION = "0.8.0"
TARGET = WORK / "output" / f"GBR-en-{VERSION}.iso"
POOL = 0x14274c
TABLE = 0x1428c0
END = 0x142944
CODE = 0x6bd1c + 0xc0
DATA = 0x1501c0
GROWTH = 0x48000


def extend_prx(boot):
    # Segment-relative relocations keep the data and BSS displacements intact.
    # Extend the read-only segment before moving the second load segment.
    result = bytearray(boot[:DATA]) + bytearray(GROWTH) + boot[DATA:]
    for field in (0x44, 0x48, 0x58, 0x5c, 0x78, 0x20):
        put(result, field, word(boot, field) + GROWTH)
    sections = word(result, 0x20)
    for i in range(36):
        section = sections + i*40
        if word(result, section+16) >= DATA:
            put(result, section+16, word(result, section+16)+GROWTH)
        if word(result, section+12) >= DATA-0xc0:
            put(result, section+12, word(result, section+12)+GROWTH)
    put(result, sections+28*40+20, word(boot, word(boot, 0x20)+28*40+20)+GROWTH)
    return result


def widths():
    table = bytearray([8] * 96)
    for letters, width in [(".,:;!'|", 4), ("ilI", 6), ("fjrt()[]", 7), ("MWmw@%", 11),
                           ("ABCDEFGHKNOPQRSTUVWXYZ", 9), ("1", 7)]:
        for letter in letters:
            table[ord(letter)-32] = width
    return table


def renderer(data):
    # Preserve the original HI16/LO16 pair at 6bd20/24. The other
    # relocation sites stay in place, including the jump to 6bcb8.
    table = TABLE - 0xc0
    words = {
        0x1c: 0x24aaffe0,  # addiu t2,a1,-32
        0x20: 0x3c080000 | ((table+0x8000)>>16),
        0x24: 0x25080000 | (table & 0xffff),
        0x28: 0x2d4b005f,  # sltiu t3,t2,95
        0x2c: 0x000b500a,  # movz t2,zero,t3
        0x30: 0x010a4021,  # addu t0,t0,t2
        0x34: 0x910a0000,  # lbu t2,0(t0)
        0x38: 0x01460018,  # mult t2,a2
        0x3c: 0x00003012,  # mflo a2
        0x4c: 0x24c60008,  # round to nearest
        0x50: 0x00063103,  # sra a2,a2,4
        0x54: 0,
    }
    for delta, op in words.items():
        put(data, CODE+delta-0x1c, op)
    data[TABLE:TABLE+96] = widths()


def save_ui(prx):
    import re
    for row in (LANG/"save_ui.txt").read_text("ascii").splitlines():
        key,text = row.split(" ",1)
        address = int(key,16)
        if address in (0x1415cc,0x141664):
            text = text.rstrip()+" "
        value = text.replace("\\n","\n").encode("ascii")
        positions = [address]
        if 0x1415cc <= address <= 0x141714:
            positions.append(address+0x14c150-0x1415cc)
        for offset in positions:
            start = offset+192
            end = prx.index(0,start)
            old = prx[start:end]
            if len(old)<len(value) or re.findall(rb"%.",old)!=re.findall(rb"%.",value):
                raise ValueError(key)
            prx[start:end] = value.ljust(len(old),bytes(1))
    print("Save sample",prx[0x14c504+192:0x14c504+212])


def rebuild(boot):
    rows = {r["id"]: r for r in records(boot)}
    translations = {}
    for path in LANG.glob("*.en.json"):
        for change in json.loads(path.read_text("utf8")):
            key = change["id"]
            row = rows[key]
            if key in translations or change["hash"] != row["hash"]:
                raise ValueError(key)
            text = change["en"]
            if TOKENS.findall(text) != row["tokens"] or not all(32 <= ord(c) < 127 or c in "\n×" for c in text):
                raise ValueError(key)
            translations[key] = text
    result = extend_prx(boot)
    save_ui(result)
    cursor = POOL
    extra = DATA
    pool = {}
    expected = {}
    for key, text in sorted(translations.items()):
        row = rows[key]
        pos = row["offset"]
        raw = text.encode("cp932") + b"\0"
        if POOL <= pos < END:
            if len(row["refs"]) != 1 or cursor + len(raw) > TABLE:
                raise ValueError(key)
            for ptr in row["refs"]:
                put(result, ptr + (GROWTH if ptr >= DATA else 0), cursor-0xc0)
            pos = cursor
            cursor += len(raw)
        elif row["refs"]:
            if pos == 0x1483cc:
                # Tuning also passes the original address directly.
                if len(raw)>row["bytes"]:
                    raise ValueError(key)
                result[pos:pos+len(raw)] = raw
            if raw not in pool:
                pool[raw] = extra
                extra += len(raw)
            pos = pool[raw]
            if extra > DATA+GROWTH:
                raise ValueError("Translation pool full")
            for ptr in row["refs"]:
                put(result, ptr + (GROWTH if ptr >= DATA else 0), pos-0xc0)
        elif pos >= DATA:
            pos += GROWTH
            if len(raw) > row["bytes"]:
                raise ValueError(key)
            if row["category"]=="pilot_name":
                result[pos:pos+32] = bytes(32)
        elif len(raw) > row["bytes"]:
            raise ValueError(key)
        result[pos:pos+len(raw)] = raw
        expected[key] = pos
    if any(r["id"] not in translations for r in rows.values() if POOL <= r["offset"] < END):
        raise ValueError("Incomplete menu pool")
    result[cursor:END] = bytes(END-cursor)
    renderer(result)
    from subtitles import install
    import radio
    install(result,extra,radio.BASE+192)
    with open_disc() as source:
        radio.install(result,source,DATA+GROWTH)
    for key, pos in expected.items():
        if result[pos:result.index(0, pos)].decode("cp932") != translations[key]:
            raise ValueError(key)
        for ptr in rows[key]["refs"]:
            if word(result, ptr+(GROWTH if ptr >= DATA else 0))+0xc0 != pos:
                raise ValueError(key)
    if len(result) != SIZE+GROWTH or result[0x1bf9c0+GROWTH:0x2486a8+GROWTH] != boot[0x1bf9c0:0x2486a8]:
        raise ValueError("PRX layout")
    print(len(expected), "verified strings")
    print("Sample", translations["boot:142bec"])
    return result


def build():
    from graphics import graphics
    from archive import FILESET
    disc = open_disc()
    boot = disc[BOOT:BOOT+SIZE]
    patched = rebuild(boot)
    archive, updates = graphics(disc)
    if "--write" not in sys.argv:
        return
    temp = TARGET.with_suffix(".tmp")
    shutil.copyfile(SOURCE, temp)
    with temp.open("r+b") as output:
        pos = len(disc)
        output.seek(pos)
        output.write(patched)
        output.write(bytes(-len(patched) % 2048))
        archive_start = output.tell()
        output.write(archive)
        output.write(bytes(-len(archive) % 2048))
        sectors = output.tell()//2048
        for offset, value in ((2, archive_start//2048), (10, len(archive))):
            output.seek(25*2048+148+offset)
            output.write(struct.pack("<I",value)+struct.pack(">I",value))
        for start, data in updates.items():
            output.seek(start)
            output.write(data)
            output.seek(start)
            if output.read(len(data)) != data:
                raise ValueError("Asset readback")
        output.seek(archive_start)
        if output.read(len(archive)) != archive:
            raise ValueError("Archive readback")
        for record in (24*2048+96, 24*2048+152):
            for offset, value in ((2, pos//2048), (10, len(patched))):
                output.seek(record+offset)
                output.write(struct.pack("<I",value)+struct.pack(">I",value))
        output.seek(16*2048+80)
        output.write(struct.pack("<I",sectors)+struct.pack(">I",sectors))
        for record in (24*2048+96, 24*2048+152):
            output.seek(record+2)
            pos = struct.unpack("<I",output.read(4))[0]*2048
            output.seek(pos)
            if output.read(len(patched)) != patched:
                raise ValueError("Readback")
    temp.replace(TARGET)
    print(TARGET)


if __name__ == "__main__":
    build()
