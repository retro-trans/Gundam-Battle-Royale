"""Inspect and replace PSP swizzled, indexed 4-bit labels."""
from archive import *
from PIL import Image, ImageDraw, ImageFont
import re
from extract import LANG
import json


def pixels(data):
    fmt, order, width, height, bits = struct.unpack_from("<5H", data, 68)
    if (fmt, order, bits) == (4, 0, 4):
        for y in range(height):
            for x in range(0, align(width,32), 2):
                yield x,y
        return
    if (fmt, order, bits) != (4, 1, 4):
        raise ValueError((fmt, order, bits))
    for y in range(0, align(height,8), 8):
        for x in range(0, align(width,32), 32):
            for row in range(y, y+8):
                for col in range(x, x+32, 2):
                    yield col, row


def decode(data):
    width, height = struct.unpack_from("<HH", data, 72)
    palette = word(data,56)+128
    colors = [tuple(data[i:i+4]) for i in range(palette, palette+64, 4)]
    image = Image.new("RGBA", (width,height))
    for i,(x,y) in enumerate(pixels(data)):
        if y < height and x < width:
            value = data[128+i]
            image.putpixel((x,y), colors[value & 15])
            if x+1 < width:
                image.putpixel((x+1,y), colors[value >> 4])
    return image


def label(data, text, key):
    image = decode(data)
    width,height = image.size
    alpha = Image.new("L", image.size)
    draw = ImageDraw.Draw(alpha)
    max_size = 10 if key.startswith(("mt_pt_","v_mc2")) else 12 if key.startswith(("mt_ft_","mi_p","co_")) else height
    for size in range(min(height, max_size), 6, -1):
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", size)
        left, top, right, bottom = draw.textbbox((0,0), text, font=font)
        if right-left <= width-2 and bottom-top <= height-2:
            break
    if right-left > width-2:
        alpha = Image.new("L", (right-left, height))
        draw = ImageDraw.Draw(alpha)
    x = 1-left
    if key.startswith("mt_ft_"):
        x = width-right-4
    elif key.startswith(("mi_p","mi_r","re_ft_","cm_h","vs_n","vs_x","mt_pt_")):
        x = (width-right-left)//2
    y = 0 if key.startswith("mt_pt_") else (height-bottom-top)//2
    draw.text((x, y), text, font=font, fill=255)
    if alpha.width != width:
        alpha = alpha.resize(image.size, Image.Resampling.LANCZOS)
    palette = word(data,56)+128
    levels = [data[palette+4*i+3] for i in range(16)]
    if min(levels)>0 or key.startswith("mt_pt_"):
        levels = [data[palette+4*i+1] for i in range(16)]
        low,high = min(levels),max(levels)
        levels = [round((a-low)*255/(high-low)) for a in levels]
    indices = [min(range(16),key=lambda j:abs(levels[j]-a)+int(data[palette+4*j]==0 and a>0)*256)
               for a in range(256)]
    if key.startswith("mi_p"):
        indices[0] = levels.index(0)
    if key in ("vs_s00.gim","vs_s09.gim","vs_s12.gim","vs_m00.gim","vs_m10.gim","vs_m11.gim") and height>=32:
        mask = Image.new("L",image.size)
        draw = ImageDraw.Draw(mask)
        for size in range(20,8,-1):
            font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",size)
            left,top,right,bottom = draw.textbbox((0,0),text,font=font)
            if right-left <= width-6:
                break
        draw.text(((width-right)//2,(height-bottom-top)//2),text,font=font,fill=255)
        alpha = mask
    if key.startswith(("ex_0","mi_ng","rb_0","rc_0","o_oi","opew_")):
        alpha = Image.new("L", image.size)
        draw = ImageDraw.Draw(alpha)
        limit = 80 if key=="ex_02.gim" else 15 if key=="ex_03.gim" else height-2
        for size in range(limit, 5, -1):
            font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", size)
            left,top,right,bottom = draw.textbbox((0,0),text,font=font)
            if right-left <= width-6 and bottom-top <= height-2:
                break
        y = (height-bottom-top)//2
        if key=="ex_02.gim":
            draw.rectangle((1,1,width-2,height-2),outline=255,width=3)
            y = 20-top
            draw.text((width//2,120),"- WARNING -",font=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",16),anchor="mm",fill=255)
        if key.startswith("mi_ng"):
            y = 4-top
            draw.text((width//2,30),"Selection error",font=ImageFont.truetype("C:/Windows/Fonts/ariali.ttf",11),anchor="mm",fill=255)
        draw.text(((width-right-left)//2,y),text,font=font,fill=255)
        if key.startswith(("o_oi","mi_ng")):
            levels = [data[palette+4*j+3] for j in range(16)]
            if key.startswith("mi_ng"):
                levels = [data[palette+4*j+1] for j in range(16)]
            indices = [min(range(16),key=lambda j:abs(levels[j]-a)) for a in range(256)]
    if key.startswith("ts_"):
        alpha = Image.new("L",image.size)
    if key == "cm_s05.gim":
        alpha = image.getchannel("A")
        draw = ImageDraw.Draw(alpha)
        draw.rectangle((0,40,93,51), fill=0)
        draw.text((46,39),"Cpl",font=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",11),fill=255)
    if key == "vs_font.gim":
        alpha = image.getchannel("A")
        draw = ImageDraw.Draw(alpha)
        draw.rectangle((100,0,109,9),fill=0)
        draw.text((101,-1),"m",font=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",10),fill=255)
    if key in ("gp03.gim","gp07.gim","gp08.gim","gp09.gim","gp10.gim","gp11.gim"):
        fields = {
            "gp03.gim": [(1,0,"Kills"),(1,19,"Deaths"),(100,0,"Clear Rate"),(201,0,"%"),(192,24,"Rating")],
            "gp07.gim": [(0,0,"Score"),(52,0,"Time"),(117,0,"Rank")],
            "gp08.gim": [(0,0,"MS Battles"),(0,23,"Win Rate"),(0,51,"Co-op Games"),(0,76,"Clear Rate")],
            "gp09.gim": [(0,0,"Kills"),(0,23,"Deaths"),(0,51,"Kills"),(0,76,"Deaths")],
            "gp10.gim": [(0,0,"W"),(0,23,"L"),(0,51,"OK"),(0,76,"NG")],
            "gp11.gim": [(0,0,"Draws"),(0,23,"Rank"),(0,76,"Rank")],
        }
        alpha = Image.new("L",image.size)
        draw = ImageDraw.Draw(alpha)
        for x,y,field in fields[key]:
            font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",11 if key!="gp10.gim" else 9)
            draw.text((x,y),field,font=font,fill=255)
    if key in ("vs_m04.gim","vs_m06.gim","vs_m08.gim","vs_m14.gim") and height>20:
        fields = {
            "vs_m04.gim": ("Map","Time","Day","Sky","View"),
            "vs_m06.gim": ("Mode","Rules"),
            "vs_m08.gim": ("Mode","Rules","Map","Time","Side"),
            "vs_m14.gim": ("Mode","Time","Tune","Rules","Terrain"),
        }[key]
        alpha = Image.new("L",image.size)
        draw = ImageDraw.Draw(alpha)
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",9)
        for i, field in enumerate(fields):
            draw.text((0,i*(24 if height==106 else 17)-1),field,font=font,fill=255)
    result = bytearray(data)
    for i,(x,y) in enumerate(pixels(data)):
        a = indices[alpha.getpixel((x,y))] if x < width and y < height else indices[0]
        b = indices[alpha.getpixel((x+1,y))] if x+1 < width and y < height else indices[0]
        result[128+i] = a | (b << 4)
    return bytes(result)


def colored_label(data, text, campaign=False):
    """Edit the indexed header of a campaign card or selected keyboard tab."""
    fmt, order, w, h, bits = struct.unpack_from("<5H",data,68)
    if (fmt,order,bits) != (5,1,8):
        raise ValueError(text)
    result = bytearray(data)
    palette = word(data,56)+128
    colors = [tuple(data[i:i+4]) for i in range(palette,palette+1024,4)]
    def index(x,y):
        return 128+((y//8)*(align(w,16)//16)+x//16)*128+(y%8)*16+x%16
    if campaign:
        for y in range(1,18):
            for x in range(2,w-2):
                result[index(x,y)] = data[index(w-5,y)]
    else:
        for y in range(2,h-2):
            for x in range(3,w-3):
                result[index(x,y)] = data[index(2,y)]
    mask = Image.new("L",(w,h))
    draw = ImageDraw.Draw(mask)
    for size in range(13,6,-1):
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",size)
        left,top,right,bottom = draw.textbbox((0,0),text,font=font)
        if right-left < w-6:
            break
    x = 3 if campaign else (w-right)//2
    draw.text((x, (h-bottom-top)//2 if not campaign else 2-top),text,font=font,fill=255)
    white = max(range(256),key=lambda i:sum(colors[i]))
    black = min((i for i in range(256) if colors[i][3]),key=lambda i:sum(colors[i][:3]))
    if campaign:
        for y in range(1,17):
            for x in range(1,w-3):
                if mask.getpixel((x,y))>50:
                    result[index(x+1,y+1)] = black
    for y in range(h):
        for x in range(w):
            if mask.getpixel((x,y)) > 90:
                result[index(x,y)] = white
    return bytes(result)


def weapon_panel(data):
    result = bytearray(data)
    for y,text in ((0,"Main"),(36,"Sub"),(48,"Melee"),(60,"SP")):
        mask = Image.new("L",(30,10))
        ImageDraw.Draw(mask).text((0,-1),text,font=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",10),fill=255)
        for i,(x,row) in enumerate(pixels(data)):
            if y<=row<y+10:
                result[128+i] = sum((mask.getpixel((x+j,row-y))//16) << (j*4)
                                    for j in range(2) if x+j<30)
    return bytes(result)


def labels(files, translations):
    result = {}
    for line in (LANG / "labels.txt").read_text("utf8").splitlines():
        group, *titles = line.split()
        if len(group) != 2:
            result[group+".gim"] = " ".join(titles)
            continue
        pattern = rf"(?:tm_|g)?{group}_\d{{5}}.gim" if group.startswith("m") else rf"(?:mn_|g){group}_\d+.gim"
        keys = sorted({k.split("_",1)[-1] if k.startswith(("tm_","mn_")) else k.lstrip("g")
                       for k in files if re.fullmatch(pattern,k)})
        if len(keys) != len(titles):
            raise ValueError((group, len(keys),len(titles)))
        for key,title in zip(keys,titles):
            text = translations.get("boot:"+title, title.replace("_"," "))
            for prefix in ("","tm_","mn_","g","mb_","ts_"):
                if prefix+key in files:
                    result[prefix+key] = text
    return result


def repack(bundle, updates):
    result = bytearray(bundle[:word(bundle,36)])
    for record, path, start, size, packed in entries(bundle):
        name = path.rsplit("/",1)[-1]
        chunk = bundle[start:start+packed]
        if name in updates:
            old, new = updates[name]
            source = unpack(chunk)
            if source == old and len(new) == size:
                chunk = pack(new)
            elif name in ("vs_m04.gim","vs_m06.gim","vs_m08.gim","vs_m14.gim") and size>1000:
                chunk = pack(label(source, "", name))
            elif name == "vs_m15.gim" and size == 856:
                chunk = pack(label(source, "MS Battle", name))
            elif name in ("vs_m00.gim","vs_m10.gim","vs_m11.gim") and size>2000:
                title = {"vs_m00.gim":"Battlefield","vs_m10.gim":"Mission Select","vs_m11.gim":"Rules"}[name]
                chunk = pack(label(source,title,name))
            elif not name.startswith("vs_m"):
                raise ValueError(path)
        put(result,record+4,len(result))
        put(result,record+12,len(chunk))
        result.extend(chunk)
        result.extend(bytes(-len(result) % 16))
    return bytes(result)


def graphics(disc):
    files,sets = catalog(disc)
    translations = {r["id"]:r["en"] for path in LANG.glob("*.en.json")
                    for r in json.loads(path.read_text("utf8"))}
    updates = {}
    for key,text in labels(files,translations).items():
        _,pos,size = files[key]
        original = disc[pos:pos+size]
        if key.startswith(("mb_","cm_h0")) and original[68] == 5:
            changed = colored_label(original,text,key.startswith("mb_"))
        elif key == "mi_p11.gim":
            changed = weapon_panel(original)
        else:
            changed = label(original,text,key)
        updates[key] = original,changed
    changes = {}
    archive = bytearray(disc[FILESET:FILESET+61843856])
    for name,(record,pos,size) in sets.items():
        bundle = disc[pos:pos+size]
        if not any(path.rsplit("/",1)[-1] in updates for _,path,*_ in entries(bundle)):
            continue
        new = repack(bundle,updates)
        archive.extend(bytes(-len(archive)%2048))
        offset = len(archive)
        archive.extend(new)
        put(archive,0x50+record+8,offset)
        put(archive,0x50+record+12,len(new))
        changes[INDEX+0x4c438+record+8] = struct.pack("<II",offset,len(new))
        print(name,len(new))
    print(len(updates),"labels",len(changes),"bundles")
    for name,(_,data) in updates.items():
        changes[files[name][1]] = data
    return archive,changes


def sheet(pattern, name):
    disc = open_disc()
    files,_ = catalog(disc)
    selected = [k for k in files if re.fullmatch(pattern,k)]
    canvas = Image.new("RGB", (650, 36*((len(selected)+2)//3)), "#28354a")
    draw = ImageDraw.Draw(canvas)
    for i,key in enumerate(selected):
        _,p,n = files[key]
        x = i%3*216
        y = i//3*36
        draw.text((x,y),key,fill="white")
        try:
            im = decode(disc[p:p+n])
        except ValueError:
            continue
        canvas.paste(im,(x,y+14),im)
    canvas.save(WORK / "ui" / (name+".png"))
