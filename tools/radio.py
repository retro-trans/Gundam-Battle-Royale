"""Match game voice RIFF buffers at ATRAC startup and stamp captions at swap."""
import struct
from archive import WORK, catalog, word, put
from subtitles import assemble, FONT

PLAY = 0x863ac
SWAP = 0x102f9c
BASE = 0x170000
STATE = BASE + 768
TABLE = STATE + 16


def translations():
    lang = WORK/"translation/en"
    lines = {}
    for row in (lang/"radio.txt").read_text("utf8").splitlines():
        number, text = row.split(" ",1)
        variants = text.split("|")
        if len(variants) not in (1,2) or f"voe_ner_{number}.at3" in lines:
            raise ValueError(row)
        for prefix,caption in zip(("voe_ner","voz_yki"),variants if len(variants)==2 else variants*2):
            lines[f"{prefix}_{number}.at3"] = caption
    for row in (lang/"pilots_voice.txt").read_text("utf8").splitlines():
        key,text = row.split(" ",1)
        if key+".at3" in lines:
            raise ValueError(key)
        lines[key+".at3"] = text
    return lines


def fingerprint(disc, pos):
    return word(disc,pos+880)^word(disc,pos+1232)^word(disc,pos+80)


def layout(text):
    """Center in the gap between the radar and weapon panels."""
    if len(text)<=28:
        return text.center(28).encode().ljust(56,b"\0")
    choices = [(text[:i],text[i+1:]) for i,c in enumerate(text)
               if c==" " and max(i,len(text)-i-1)<=28]
    if not choices:
        raise ValueError(("No word break",text))
    def cost(pair):
        left,right=pair
        return abs(len(left)-len(right)) - (10 if left[-1] in "!.?" else 0)
    return "".join(line.center(28) for line in min(choices,key=cost)).encode()


def payload(disc):
    files,_ = catalog(disc)
    ids = {name:fingerprint(disc,p) for name,(_,p,l) in files.items() if name.endswith(".at3")}
    if len(set(ids.values()))!=len(ids) or 0 in ids.values():
        raise ValueError("Ambiguous voice clip")
    table = bytearray()
    lines = translations()
    if lines.keys() != ids.keys():
        raise ValueError(lines.keys() ^ ids.keys())
    for name,text in lines.items():
        if not text.strip() or len(text)>56 or not text.isascii() or not text.isprintable():
            raise ValueError((name,text))
        _,pos,size = files[name]
        frames = max(55,round(word(disc,pos+80)*30/44100)+10)
        # The Versus draw freezes the last battle frame behind the scores.
        if name=="vpe_kai_016.at3":
            frames = 55
        table.extend(struct.pack("<II56s",ids[name],frames,layout(text)))
    print(len(lines),"voice captions")
    play = assemble(f"""
        li $t0,{STATE-PLAY-8}
        addu $t0,$ra,$t0
        sltiu $t1,$a1,1236
        bnez $t1,done
        andi $t2,$a0,3
        bnez $t2,done
        nop
        lw $t1,880($a0)
        lw $t2,1232($a0)
        lw $t3,80($a0)
        xor $t1,$t1,$t2
        xor $t1,$t1,$t3
        sw $t1,8($t0)
        addiu $t2,$t0,16
    find:
        lw $t3,0($t2)
        beqz $t3,done
        nop
        bne $t3,$t1,find
        addiu $t2,$t2,64
        lw $t4,-60($t2)
        addiu $t2,$t2,-56
        sw $t2,0($t0)
        sw $t4,4($t0)
    done:
        li $t9,{0x121878-PLAY-8}
        addu $t9,$ra,$t9
        jr $t9
        nop
    """)
    swap = assemble(f"""
        li $t0,{STATE-SWAP-8}
        addu $t0,$ra,$t0
        lw $t1,4($t0)
        beqz $t1,done
        lw $t2,0($t0)
        addiu $t1,$t1,-1
        sw $t1,4($t0)
        li $t3,512
        bne $a1,$t3,done
        sltiu $t3,$a2,3
        beqz $t3,done
        li $t4,{FONT-SWAP-8}
        addu $t4,$ra,$t4
        li $t5,0x40000000
        or $t5,$a0,$t5
        li $t3,{184*1024+128*2}
        addu $t5,$t5,$t3
        lbu $t8,28($t2)
        bnez $t8,line
        li $t9,2
        li $t9,1
        addiu $t5,$t5,8192
    line:
        li $t6,28
    character:
        lbu $t0,0($t2)
        addiu $t2,$t2,1
        sll $t0,$t0,4
        addu $t0,$t0,$t4
        li $t1,16
    row:
        lbu $t3,0($t0)
        addiu $t0,$t0,1
        li $t7,8
    bit:
        andi $t8,$t3,128
        sltu $t8,$zero,$t8
        subu $t8,$zero,$t8
        ori $t8,$t8,0x8000
        sh $t8,0($t5)
        sll $t3,$t3,1
        addiu $t7,$t7,-1
        bnez $t7,bit
        addiu $t5,$t5,2
        addiu $t1,$t1,-1
        bnez $t1,row
        addiu $t5,$t5,1008
        addiu $t6,$t6,-1
        bnez $t6,character
        addiu $t5,$t5,-16368
        addiu $t9,$t9,-1
        bnez $t9,line
        addiu $t5,$t5,15936
    done:
        li $t9,{0x121910-SWAP-8}
        addu $t9,$ra,$t9
        jr $t9
        nop
    """)
    if len(play)>256 or len(swap)>512:
        raise ValueError("Voice code overflow")
    return play.ljust(256,b"\0")+swap.ljust(512,b"\0")+bytes(16)+table+bytes(64)


def install(prx,disc,limit):
    data = payload(disc)
    if BASE+192+len(data)>limit:
        raise ValueError("Voice pool overflow")
    prx[BASE+192:BASE+192+len(data)] = data
    for site,old,new in [(PLAY,0x121878,BASE),(SWAP,0x121910,BASE+256)]:
        if word(prx,site+192)!=0xc000000+old//4:
            raise ValueError(site)
        put(prx,site+192,0xc000000+new//4)
