"""Draw English captions in the 32-bit movie framebuffer before presentation."""
import struct
import sys
from PIL import Image, ImageDraw, ImageFont
from archive import WORK, word, put
from captions import FILES, cues

sys.path.insert(0, str(WORK / "source/asm"))
from keystone import Ks, KS_ARCH_MIPS, KS_MODE_MIPS32

# Module offsets. Both existing JAL sites have R_MIPS_26 relocations.
OPEN = 0xcc72c
DISPLAY = 0xcd6f8
START = 0x160000
STATE = START + 0x400
FONT = STATE + 16
PIXELS = FONT + 128*16
RECORDS = PIXELS + 256*32


def glyphs():
    font = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf",14)
    result = bytearray(128*16)
    for code in range(32,127):
        im = Image.new("1",(8,16))
        ImageDraw.Draw(im).text((0,0),chr(code),font=font,fill=1)
        result[code*16:code*16+16] = im.tobytes()
    return result


def movie_id(name):
    key = 0
    for c in ("m_"+name+".pmf").encode():
        key = (key*33+c)&0xffffffff
    return key


def records():
    table = bytearray()
    for index,group in cues():
        for start,end,text in group:
            lines = text.splitlines()
            top = 16
            rows = 15
            if index==12:
                top = 236
                rows = 1
            elif index==2:
                top = 208
                rows = 4
            elif index in (8,9):
                upper = index==8 and (45<=start<52 or start==78 or 177<=start<=202 or start>=217)
                top = 8 if upper else 188
                rows = 5
            if len(lines)>rows or max(map(len,lines))>60:
                raise ValueError(text)
            pad = (rows-len(lines))//2
            content = [""]*pad+lines+[""]*(rows-pad-len(lines))
            table.extend(struct.pack("<IHHII",movie_id(FILES[index]),round(start*30),round(end*30),
                                     top*2048,rows*60))
            for line in content:
                table.extend(line.center(60).encode("ascii"))
    return table+bytes(16)


def assemble(source):
    return bytes(Ks(KS_ARCH_MIPS,KS_MODE_MIPS32).asm(".set noreorder\n"+source)[0])


def install(prx, free, limit):
    init = assemble(f"""
        li $t0, {STATE-OPEN-8}
        addu $t0,$ra,$t0
        move $t1,$s3
        move $t2,$zero
        li $t4,47
    scan:
        lbu $t3,0($t1)
        beqz $t3,found
        addiu $t1,$t1,1
        sll $t5,$t2,5
        addu $t2,$t2,$t5
        addu $t2,$t2,$t3
        bne $t3,$t4,scan
        nop
        b scan
        move $t2,$zero
    found:
        sw $t2,0($t0)
        sw $zero,4($t0)
        li $t9,{0x1219c8-OPEN-8}
        addu $t9,$ra,$t9
        jr $t9
        nop
    """)
    # Expand each possible eight-pixel row once at build time.
    colors = (0xff24180c,0xffffffff)
    pixels = b"".join(struct.pack("<I",colors[(mask>>bit)&1])
                      for mask in range(256) for bit in reversed(range(8)))
    copy_row = "\n".join(f"lw $v0,{i}($t7)\nsw $v0,{i}($t4)" for i in range(0,32,4))
    draw = assemble(f"""
        li $t0,{STATE-DISPLAY-8}
        addu $t0,$ra,$t0
        lw $t1,0($t0)
        lw $t2,4($t0)
        addiu $t3,$t2,1
        sw $t3,4($t0)
        addiu $t3,$t0,{RECORDS-STATE}
    scan:
        lw $t4,0($t3)
        beqz $t4,done
        lw $t5,12($t3)
        bne $t1,$t4,next
        lhu $t4,4($t3)
        sltu $t4,$t2,$t4
        bnez $t4,next
        lhu $t4,6($t3)
        sltu $t4,$t2,$t4
        bnez $t4,draw
        nop
    next:
        addu $t3,$t3,$t5
        b scan
        addiu $t3,$t3,16
    draw:
        lw $t4,8($t3)
        addu $t4,$a0,$t4
        lui $t6,0x4000
        or $t4,$t4,$t6
        addiu $t0,$t0,16
        addiu $t3,$t3,16
        addiu $t8,$t0,{PIXELS-FONT}
    row:
        li $t1,60
    glyph:
        lbu $t2,0($t3)
        addiu $t3,$t3,1
        sll $t2,$t2,4
        addu $t2,$t2,$t0
        li $t6,16
    line:
        lbu $t7,0($t2)
        addiu $t2,$t2,1
        sll $t7,$t7,5
        addu $t7,$t7,$t8
        {copy_row}
        addiu $t6,$t6,-1
        bnez $t6,line
        addiu $t4,$t4,2048
        addiu $t4,$t4,-32736
        addiu $t1,$t1,-1
        bnez $t1,glyph
        addiu $t5,$t5,-1
        bnez $t5,row
        addiu $t4,$t4,30848
    done:
        li $t9,{0x121910-DISPLAY-8}
        addu $t9,$ra,$t9
        jr $t9
        nop
    """)
    payload = (init.ljust(256,b"\0")+draw).ljust(1024,b"\0")+bytes(16)+glyphs()+pixels+records()
    offset = START+192
    if free>offset or offset+len(payload)>limit or len(init)>256 or len(draw)>768:
        raise ValueError("Subtitle pool overflow")
    for site,old,new in [(OPEN,0x1219c8,START),(DISPLAY,0x121910,START+256)]:
        if word(prx,site+192)!=0xc000000+old//4:
            raise ValueError(site)
        put(prx,site+192,0xc000000+new//4)
    prx[offset:offset+len(payload)] = payload
    print("Subtitle bytes",len(payload),"remaining",limit-offset-len(payload))
