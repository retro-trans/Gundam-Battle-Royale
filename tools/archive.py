"""Disc layout for ULJS-00083 v1.02. All offsets are in bytes."""
from collections import defaultdict
from hashlib import sha1
import mmap
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
SOURCE = WORK / "output/Gundam Battle Royale (Japan, Asia).iso"
SHA1 = "d250dff383d7f238c4f7109d1edc67f704e37a8c"
INDEX = 334752 * 2048
GUNDAM = 187728 * 2048
FILESET = 157520 * 2048
BOOT = 21712*2048
EBOOT = 32*2048
SIZE = 2395704


def word(data, pos):
    return struct.unpack_from("<I", data, pos)[0]


def put(data, pos, value):
    struct.pack_into("<I", data, pos, value)


def align(n, step):
    return (n + step - 1) // step * step


def open_disc(path=SOURCE, writable=False):
    with path.open("r+b" if writable else "rb") as file:
        disc = mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_WRITE if writable else mmap.ACCESS_READ)
    if path == SOURCE and (writable or sha1(disc).hexdigest() != SHA1):
        raise ValueError("Expected original ULJS-00083 revision 1.02")
    return disc


def catalog(disc):
    index_start = word(disc, 25*2048+264+2)*2048
    fileset = word(disc, 25*2048+148+2)*2048
    gundam = word(disc, 25*2048+206+2)*2048
    index = disc[index_start:index_start+505050]
    if index[:4] != b"PIDX":
        raise ValueError("Bad index")
    names = word(index, 32)
    def name(offset):
        start = names + offset
        return index[start:index.index(0, start)].decode("cp932")
    files = {}
    for i in range(12, word(index, 16)):
        record = 0x70 + i * 24
        _, key, _, pos, length, _ = struct.unpack_from("<6I", index, record)
        files[name(key)] = (record, gundam + pos, length)
    sets = {}
    base = word(index, 24)
    for i in range(word(index, base)):
        record = base + word(index, base+4+i*4)
        key, _, pos, length, count = struct.unpack_from("<5I", index, record)
        sets[name(key)] = (record-base, fileset + pos, length)
        if disc[fileset+pos:fileset+pos+4] != b"FSTS" or word(disc, fileset+pos+4) != count:
            raise ValueError(name(key))
    return files, sets


def entries(data):
    names = word(data, 12)
    for i in range(word(data, 4)):
        record = 32 + i*16
        key, pos, size, packed = struct.unpack_from("<4I", data, record)
        start = names+key
        path = data[start:data.index(0, start)].decode("cp932")
        if pos+packed > len(data):
            raise ValueError(path)
        yield record, path, pos, size, packed


def unpack(data):
    """LZSS decoder with, including its initial zero dictionary."""
    size = word(data, 4)
    stream = bytes(b ^ 0x72 for b in data[8:])
    output = bytearray(4096)
    cursor = 0
    while len(output) < size+4096:
        flags = stream[cursor]
        cursor += 1
        for bit in range(8):
            if flags & (1 << bit):
                output.append(stream[cursor])
                cursor += 1
            else:
                lo, hi = stream[cursor:cursor+2]
                cursor += 2
                slot = lo | (hi & 240) << 4
                distance = (len(output) + 4078 - slot) % 4096 or 4096
                for _ in range((hi & 15)+3):
                    output.append(output[-distance])
            if len(output) >= size+4096:
                break
    if len(output) != size+4096 or cursor != len(stream):
        raise ValueError("Bad LZSS length")
    return bytes(output[4096:])


def pack(data):
    output = bytearray()
    slots = defaultdict(list)
    pos = 0
    while pos < len(data):
        flag = len(output)
        output.append(0)
        for bit in range(8):
            if pos == len(data):
                break
            length = 0
            for previous in reversed(slots[data[pos:pos+3]]):
                if pos-previous > 4096:
                    break
                match = 3
                while match < 18 and pos+match < len(data) and data[pos+match] == data[previous+match]:
                    match += 1
                if match > length:
                    length = match
                    slot = (previous+4078) % 4096
                if match == 18:
                    break
            if length:
                output.extend((slot & 255, (slot >> 4) & 240 | (length-3)))
            else:
                output[flag] |= 1 << bit
                output.append(data[pos])
                length = 1
            for i in range(pos, pos+length):
                slots[data[i:i+3]].append(i)
            pos += length
    result = b" 3;1" + struct.pack("<I", len(data)) + bytes(b ^ 0x72 for b in output)
    if unpack(result) != data:
        raise ValueError("Compression mismatch")
    return result
