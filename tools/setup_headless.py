"""Install the verified PPSSPP libretro core into the project."""
from archive import WORK
from hashlib import sha256
from io import BytesIO
from urllib.request import urlopen
from zipfile import ZipFile
import shutil
import sys

URL = "https://buildbot.libretro.com/nightly/windows/x86_64/latest/ppsspp_libretro.dll.zip"
HASH = "85930289aa8eeb1e4672357ad4482b185ae1bcf059f6c42dcfa4de2dbe254980"
DLL = WORK / "emulator/headless/ppsspp_libretro.dll"

if __name__ == "__main__":
    if DLL.exists():
        data = DLL.read_bytes()
    else:
        with urlopen(URL, timeout=30) as response:
            data = ZipFile(BytesIO(response.read())).read(DLL.name)
    if sha256(data).hexdigest() != HASH:
        raise ValueError("Core differs from the tested build. Check the nightly version.")
    if not DLL.exists():
        DLL.parent.mkdir(parents=True, exist_ok=True)
        DLL.write_bytes(data)
    print("Verified", DLL)
    assets = WORK / "emulator/ppsspp/assets"
    target = DLL.parent / "system/PPSSPP"
    if (assets/"flash0/font/jpn0.pgf").exists() and not target.exists():
        print("Local PPSSPP assets",assets,"->",target)
        if "--install-assets" in sys.argv:
            shutil.copytree(assets,target)
    if not (target/"flash0/font/jpn0.pgf").exists():
        print("Save dialogs require the PPSSPP assets. Run with --install-assets when available.")
