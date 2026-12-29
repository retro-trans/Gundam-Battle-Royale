"""Compare original media and the on-disc English subtitle tables."""
from archive import open_disc, catalog, word
from build import TARGET
from movies import OFFSETS
from captions import cues
import radio
import subtitles


def check():
    with open_disc() as source, open_disc(TARGET) as image:
        module = word(image,24*2048+98)*2048+192
        groups = dict(cues())
        if set(groups) != set(range(len(OFFSETS))) or not all(groups.values()):
            raise ValueError("Missing movie cues")
        for pos in OFFSETS:
            size = 2048+int.from_bytes(source[pos+12:pos+16],"big")
            if source[pos:pos+4] != b"PSMF" or image[pos:pos+size] != source[pos:pos+size]:
                raise ValueError(("Movie changed",pos))
        files,_ = catalog(source)
        for name,caption in radio.translations().items():
            tile = radio.layout(caption)
            lines = [tile[i:i+28].rstrip(b"\0").strip() for i in (0,28)]
            if len(tile)!=56 or b" ".join(filter(None,lines)).decode("ascii")!=caption:
                raise ValueError(("Caption wrapping",name))
            _,pos,size = files[name]
            if size < 1236 or image[pos:pos+size] != source[pos:pos+size]:
                raise ValueError(name)
        for offset,expected in ((radio.BASE,radio.payload(source)),
                                (subtitles.RECORDS,subtitles.records())):
            pos = module+offset
            if image[pos:pos+len(expected)] != expected:
                raise ValueError(("Caption readback",offset))
        print(len(groups),"movies,",sum(map(len,groups.values())),"cues. Original media verified.")


if __name__ == "__main__":
    check()
