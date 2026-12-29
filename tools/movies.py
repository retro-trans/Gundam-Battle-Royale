"""Experimental PSMF encoder. PPSSPP shows corrupted frames. Keep out of release builds."""
from archive import WORK, open_disc
from PIL import Image, ImageDraw, ImageFont
import hashlib
import re
import subprocess
import sys
from pathlib import Path

TEXT = WORK / "translation/en/movies.txt"
CACHE = WORK / "source/movies"
AUD = re.compile(rb"\x00\x00\x00\x01\x09")
OFFSETS = [0x2cb8000,0x35b8000,0x3f38000,0x5e28000,0x6728000,0x7028000,
           0x7928000,0x8228000,0x8ba8000,0xcb60000,0xdfb0000,0xe8b8000,
           0xf238000,0xf3f8000,0xfcf8000,0x105f8000,0x10ef8000,0x117f8000]


def pages():
    for section in TEXT.read_text("utf8").strip().split("[")[1:]:
        key, text = section.split("]",1)
        yield int(key), text.strip().split("\n|\n")


def render(text, path):
    im = Image.new("RGBA",(480,272))
    draw = ImageDraw.Draw(im)
    draw.rectangle((0,0,479,271),fill="#0c1824")
    draw.line((20,24,459,24),fill="#6ca2b4")
    draw.line((20,247,459,247),fill="#6ca2b4")
    lines = text.splitlines()
    for size in range(16,10,-1):
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",size)
        if max(font.getlength(line) for line in lines) <= 424 and len(lines)*(size+4)<=210:
            break
    else:
        raise ValueError(text)
    step = size+4
    for i,line in enumerate(lines):
        draw.text((240,136+(i-(len(lines)-1)/2)*step),line,font=font,anchor="mm",fill="white")
    im.save(path)


def video_groups(data):
    groups = []
    for sector in range(2048,len(data),2048):
        pos = sector+14
        if data[sector+17]==0xbb:
            pos = data.index(b"\0\0\1\xe0",sector,sector+2048)
        if data[pos:pos+4] != b"\0\0\1\xe0":
            continue
        start = pos+9+data[pos+8]
        end = pos+6+int.from_bytes(data[pos+4:pos+6],"big")
        if end>sector+2048:
            raise ValueError("Bad PES size")
        if data[pos+7] & 128:
            groups.append([])
        groups[-1].append((start,end))
    return groups


def encode(source, pages, groups, index, quality):
    paths = [CACHE/f"{index}-{i}.png" for i in range(2)]
    for page,path in zip(pages,paths):
        render(page,path)
    end = 1000 if index in (1,7,11,17) else 970
    filters = ("[0:v]setpts=N*1001/30000/TB[v];[v][1:v]overlay=enable='lt(n,510)'[a];"
               f"[a][2:v]overlay=enable='gte(n,510)',fade=out:s={end}:n=50")
    cmd = ["ffmpeg","-loglevel","error","-f","mpeg","-i","pipe:0"]
    for path in paths:
        cmd.extend(["-i",str(path)])
    cmd.extend(["-filter_complex",filters,"-an","-r","30000/1001","-fps_mode","cfr","-c:v","libx264",
                "-preset","fast","-profile:v","main","-level","2.1","-pix_fmt","yuv420p",
                "-x264-params","aud=1:bframes=0:ref=1:scenecut=0:keyint=120:weightp=0:cabac=1:repeat-headers=1:force-cfr=1:pic-struct=1:nal-hrd=vbr:vbv-maxrate=2000:vbv-bufsize=2000",
                "-crf",str(quality),"-f","h264","pipe:1"])
    output = subprocess.run(cmd,input=source[2048:],capture_output=True,check=True).stdout
    starts = [m.start() for m in AUD.finditer(output)]
    starts.append(len(output))
    timestamps = []
    for group in groups:
        start = group[0][0]
        stamp = source[start-13:start-8] if source[start-14]==13 else source[start-10:start-5]
        timestamps.append(((stamp[0]&14)<<29) | (stamp[1]<<22) |
                          ((stamp[2]&254)<<14) | (stamp[3]<<7) | (stamp[4]>>1))
    counts = [round((b-a)/3003) for a,b in zip(timestamps,timestamps[1:])]
    counts.append(len(starts)-1-sum(counts))
    if min(counts)<=0 or max(counts)>60:
        raise ValueError(timestamps)
    if sum(counts)!=len(starts)-1:
        raise ValueError((index,sum(counts),len(starts)-1))
    result = bytearray(source)
    cursor = 0
    for group,count in zip(groups,counts):
        video = output[starts[cursor]:starts[cursor+count]]
        cursor += count
        capacity = sum(b-a for a,b in group)
        if len(video)>capacity:
            print(index,quality,cursor,len(video),capacity,flush=True)
            return None
        spare = capacity-len(video)
        padded = bytearray()
        for frame in range(cursor-count,cursor):
            padded.extend(output[starts[frame]:starts[frame+1]])
            size = spare//(cursor-frame)
            spare -= size
            if size>=6:
                padded.extend(b"\x00\x00\x00\x01\x0c" + b"\xff"*(size-6) + b"\x80")
            else:
                padded.extend(bytes(size))
        offset = 0
        for start,end in group:
            result[start:end] = padded[offset:offset+end-start]
            offset += end-start
    check = subprocess.run(["ffmpeg","-loglevel","error","-xerror","-f","mpeg","-i","pipe:0",
                            "-an","-f","null","-"],input=result[2048:],capture_output=True)
    if check.returncode or check.stderr:
        raise ValueError(check.stderr[:400])
    return result


def movies(disc, selection=None):
    CACHE.mkdir(exist_ok=True)
    for index, captions in pages():
        if selection is not None and index not in selection:
            continue
        pos = OFFSETS[index]
        if disc[pos:pos+4]!=b"PSMF" or len(captions)!=2:
            raise ValueError(index)
        length = int.from_bytes(disc[pos+12:pos+16],"big")+2048
        source = disc[pos:pos+length]
        key = hashlib.sha256(source+repr(captions).encode()+Path(__file__).read_bytes()).hexdigest()
        target = CACHE/f"{index}-{key}.pmf"
        if not target.exists():
            groups = video_groups(source)
            for quality in (28,32,36,40,44):
                result = encode(source,captions,groups,index,quality)
                if result is not None:
                    target.write_bytes(result)
                    break
            else:
                raise ValueError(f"Cannot fit movie {index}")
        print("Movie",index,flush=True)
        yield pos,target.read_bytes()


if __name__=="__main__":
    for _ in movies(open_disc(),set(map(int,sys.argv[1:])) or None):
        pass












