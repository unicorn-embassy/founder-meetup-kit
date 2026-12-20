"""Check local links and package only the public kit. Does not use Git."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/founder-meetup"
PLUGIN = ROOT / ".claude-plugin/plugin.json"
VERSION = json.loads(PLUGIN.read_text())["version"]


def inventory():
    paths = [ROOT / p for p in ("README.md","CHANGELOG.md","CONTRIBUTING.md","LICENSE",
             ".gitignore","downloads/event-planner.xlsx","tools/build_release.py",
             "examples/lakeport/README.md","examples/lakeport/event.json","examples/lakeport/invitation.md",
             ".claude-plugin/marketplace.json")] + [PLUGIN]
    for p in ("docs/cover.png","docs/demo.gif"):
        if (ROOT/p).exists():
            paths.append(ROOT/p)
    for d in (SKILL, ROOT/"tests",ROOT/".github/ISSUE_TEMPLATE"):
        paths.extend(p for p in d.rglob("*") if p.suffix in (".md",".json",".csv",".py",".yaml"))
    return sorted(paths)


def verify(paths):
    count = 0
    for p in paths:
        if p.is_symlink() or ROOT not in p.resolve().parents or not p.is_file():
            raise ValueError(f"Unexpected path: {p}")
        if p.suffix in (".png",".gif",".xlsx"):
            continue
        body = p.read_text(encoding="utf-8")
        if re.search(r"[\u2010-\u2015\u2212]|/(?:Users|home)/[\w.-]+/|[\w.+-]+@[\w.-]+\.[a-z]{2,}",body):
            raise ValueError(f"Check punctuation or private data in {p}")
        if p.suffix == ".json":
            json.loads(body)
        if p.suffix == ".csv":
            rows = list(csv.reader(body.splitlines(), strict=True))
            for n,row in enumerate(rows,1):
                if len(row)!=len(rows[0]):
                    raise ValueError(f"{p}:{n} - check CSV columns")
        if p.suffix != ".md":
            continue
        body = re.sub(r"<!--.*?-->|" + chr(96)*3 + r".*?" + chr(96)*3, "", body, flags=re.S)
        links = re.findall(r"\]\(([^)\s]+)\)", body)
        links += re.findall(r"(?<![\w/(])((?:\.\./)?(?:templates|references|checklists|stages|scripts|data)/[\w.-]+\.(?:md|csv|py|json))\b",body)
        for link in links:
            if link.startswith(("http://","https://")):
                continue
            dest,_,anchor=link.partition("#")
            target=(p.parent/dest).resolve() if dest else p
            if target not in paths and not any(target in f.parents for f in paths):
                raise ValueError(f"{p}: bad link {link}")
            if anchor:
                headings=re.findall(r"^#+ (.+)$",target.read_text(),re.M)
                if anchor not in [re.sub(r"[^\w -]","",h.lower()).replace(" ","-") for h in headings]:
                    raise ValueError(f"{p}: missing heading {anchor}")
            count+=1
    print(f"Checked {count} local references, {len(paths)} files. Review the public file list before release.")


def build(paths, dest):
    dest.mkdir(parents=True,exist_ok=True)
    sums=[]
    for kind in ("kit","skill"):
        path = dest / f"founder-meetup-{kind}-v{VERSION}.zip"
        with ZipFile(path,"w",ZIP_DEFLATED) as archive:
            for p in paths:
                if kind=="kit":
                    archive.write(p, "founder-meetup-kit/"+p.relative_to(ROOT).as_posix())
                elif SKILL in p.parents:
                    archive.write(p, "founder-meetup/"+p.relative_to(SKILL).as_posix())
                elif p.name=="LICENSE":
                    archive.write(p,"founder-meetup/LICENSE")
        with ZipFile(path) as archive:
            if archive.testzip():
                raise ValueError(f"Bad archive: {path}")
        sums.append(hashlib.sha256(path.read_bytes()).hexdigest()+"  "+path.name)
    book=ROOT/"downloads/event-planner.xlsx"
    sums.append(hashlib.sha256(book.read_bytes()).hexdigest()+"  "+book.name)
    (dest/"SHA256SUMS").write_text("\n".join(sums)+"\n")
    print("\n".join(sums))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out",type=Path,help="Build ZIP files here after checking")
    args=cli.parse_args()
    files=inventory()
    verify(files)
    if args.out:
        build(files,args.out)
