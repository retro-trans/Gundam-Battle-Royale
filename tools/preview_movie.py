"""Launch a temporary copy with one movie selected for the title slot."""
from archive import WORK, open_disc, word
from build import TARGET
from captions import FILES
from pathlib import Path
import argparse
import subprocess
import sys
import shutil
import tempfile


def preview(name, steps):
    path = f"data/movie/m_{name}.pmf".encode("ascii")+b"\0"
    if len(path)>24:
        raise ValueError(name)
    with tempfile.TemporaryDirectory(dir=WORK/"emulator") as folder:
        test = Path(folder)/"preview.iso"
        shutil.copyfile(TARGET,test)
        with open_disc(test,True) as image:
            offset = word(image,24*2048+98)*2048+192+0x142bf4
            if image[offset:offset+23]!=b"data/movie/m_title.pmf\0":
                raise ValueError("Unexpected title path")
            image[offset:offset+len(path)] = path
        subprocess.run([sys.executable,Path(__file__).with_name("headless.py"),test,*steps],check=True)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("name",choices=FILES)
    parser.add_argument("steps",nargs="+")
    args = parser.parse_args()
    preview(args.name,args.steps)
