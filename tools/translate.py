"""Import reviewed offset-keyed English text into local working records."""
from extract import LANG, MANIFEST, TOKENS
from pathlib import Path
import sys
import json


def import_batch(path):
    rows = {r["id"]: r for r in json.loads(MANIFEST.read_text("utf8"))}
    batch = {}
    for line in path.read_text("utf8").splitlines():
        if not line or line.startswith("#"):
            continue
        offset, text = line.split(" ", 1)
        key = "boot:"+offset
        row = rows[key]
        text = text.replace("|", "\n")
        if key in batch or TOKENS.findall(text) != row["tokens"]:
            raise ValueError((key, row["tokens"], text))
        if not row["refs"] and len(text.encode("cp932"))+1 > row["bytes"]:
            raise ValueError((key, row["bytes"], text))
        batch[key] = dict(row, en=text)
    print(path.name, len(batch), list(batch)[:2], list(batch)[-2:])
    if "--write" in sys.argv:
        (LANG / (path.stem+".json")).write_text(json.dumps(list(batch.values()), indent=2, ensure_ascii=False), "utf8")


if __name__ == "__main__":
    for argument in sys.argv[1:]:
        if argument != "--write":
            import_batch(Path(argument))
