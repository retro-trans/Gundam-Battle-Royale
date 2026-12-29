"""Export the English movie pages and tutorial cues for offline reading."""
from movies import pages
from archive import WORK
from html import escape
from textwrap import fill

LANG = WORK / "translation/en"
NAMES = ["Gryps War - AEUG", "AEUG Epilogue", "Staff Credits", "Operation Odessa",
         "Defense of Jaburo", "Assault on Solomon", "Assault on A Baoa Qu",
         "Federation Ending", "Tutorial 1", "Tutorial 2", "Gryps War - Titans",
         "Titans Epilogue", "Title", "Defense of Odessa", "Assault on Jaburo",
         "Defense of Solomon", "Defense of A Baoa Qu", "Zeon Ending"]
FILES = ["aeug01","aeug02","ed","efsf01","efsf02","efsf03","efsf04","efsf05",
         "op","op2","tita01","tita02","title","zeon01","zeon02","zeon03","zeon04","zeon05"]


def timestamp(seconds):
    millis = round(seconds*1000)
    return f"00:{millis//60000:02}:{millis//1000%60:02},{millis%1000:03}"


def cues():
    yield 12, [(1,6,"Gundam Battle Royale")]
    for i,text in pages():
        yield i, [(0,17,text[0]),(17,37 if i in (1,7,11,17) else 35,text[1])]
    credits = (LANG/"credits.txt").read_text("utf8").splitlines()
    cast = []
    for line in credits[1:]:
        start,end,caption = line.split(" ",2)
        cast.append((int(start),int(end),caption.replace("|","\n")))
    yield 2,cast
    for group in (LANG/"tutorials.txt").read_text("utf8").strip().split("[")[1:]:
        key, lines = group.split("]",1)
        rows = []
        for line in lines.strip().splitlines():
            start,end,caption = line.split(" ",2)
            rows.append((float(start),float(end),fill(caption,42)))
        yield int(key), rows


def export():
    target = LANG/"captions"
    target.mkdir(exist_ok=True)
    html = ['''<!DOCTYPE html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Gundam Battle Royale | Movie translations</title>
<style>body{background:#111c29;color:#edf3f9;font:17px/1.55 system-ui;max-width:48rem;margin:auto;padding:1rem}
a,time{color:#75d8eb}nav{display:grid;grid-template-columns:repeat(auto-fit,minmax(14rem,1fr));gap:.4rem}
section{border-top:1px solid #355369;margin-top:2rem}article{display:grid;grid-template-columns:6rem 1fr;margin-bottom:1.5rem}
p{margin:0;white-space:pre-line}h2{margin-bottom:1rem}</style>
<h1>Gundam Battle Royale</h1><p>English movie translations and tutorial instructions. Times are approximate. Each title links to its English subtitle file.</p><nav>''']
    groups = dict(cues())
    for i in sorted(groups):
        html.append(f'<a href="#movie{i}">{NAMES[i]}</a>')
    html.append("</nav>")
    for i,rows in sorted(groups.items()):
        path = f"m_{FILES[i]}.srt"
        html.append(f'<section id="movie{i}"><h2><a href="{path}">{NAMES[i]}</a></h2>')
        lines = []
        previous = 0
        for j,(start,end,text) in enumerate(rows,1):
            assert previous <= start < end
            previous = end
            lines.append(f"{j}\n{timestamp(start)} --> {timestamp(end)}\n{text}\n")
            html.append(f'<article><time>{timestamp(start)[3:8]}</time><p>{escape(text)}</p></article>')
        (target/path).write_text("\n".join(lines),"utf8")
        html.append('</section>')
    (target/'index.html').write_text("\n".join(html)+"</html>","utf8")
    print(len(groups),sum(len(rows) for rows in groups.values()))


if __name__=="__main__":
    export()
