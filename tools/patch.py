"""Create and test local xdelta patches against the verified disc."""
from archive import SOURCE, WORK, open_disc
from pathlib import Path
from hashlib import sha256
import os
import subprocess
import sys


def digest(path):
    with path.open("rb") as stream:
        while_data = sha256()
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            while_data.update(chunk)
        return while_data.hexdigest()


def patch(image, exe):
    target = image.with_suffix(".xdelta")
    decoded = WORK / "source" / "verify.iso"
    if not target.exists():
        subprocess.run([exe,"-e","-D","-A","-s",SOURCE,image,target],check=True)
    subprocess.run([exe,"-d","-f","-s",SOURCE,target,decoded],check=True)
    expected = digest(image)
    if digest(decoded) != expected:
        raise ValueError("Patch mismatch")
    decoded.unlink()
    print(image.name, expected, target.stat().st_size, flush=True)


if __name__ == "__main__":
    exe = os.getenv("GBR_XDELTA","xdelta3")
    open_disc().close()
    for name in sys.argv[1:]:
        patch(Path(name),exe)
