"""Export English-only records for version control."""
from archive import WORK
LANG = WORK / "translation/en"
import json


def export():
    for path in LANG.glob("*.json"):
        if path.name.endswith(".en.json"):
            continue
        rows = json.loads(path.read_text("utf8"))
        result = [{k: r[k] for k in ("id", "hash", "en") if k in r} for r in rows if r.get("en")]
        target = path.with_suffix(".en.json")
        target.write_text(json.dumps(result, indent=2, ensure_ascii=True)+"\n", encoding="ascii")
        print(target.name, len(result))


if __name__ == "__main__":
    export()
