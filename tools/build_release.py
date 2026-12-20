"""Check local links and package only the public kit. Does not use Git."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/founder-meetup"
PLUGIN = ROOT / ".claude-plugin/plugin.json"
VERSION = json.loads(PLUGIN.read_text())["version"]


# Explicit inventory. New files never become public just by being in a folder.
PUBLIC = {
    "": "README.md CHANGELOG.md CONTRIBUTING.md CREDITS.md ROADMAP.md LICENSE .gitignore",
    "tools": "build_release.py",
    "tests": "test_planner.py test_workflows.py test_release.py test_release_flows.py run_sheet.mjs",
    "docs": "cover.png",
    "downloads": "event-planner.xlsx",
    "examples": "tracks.csv practice-runs.md",
    "examples/lakeport": "README.md event.json invitation.md",
    ".claude-plugin": "plugin.json marketplace.json",
    ".github/ISSUE_TEMPLATE": "bug.md field-note.md config.yml",
}
SKILL_FILES = {
    "": "SKILL.md",
    "data": "tasks.json city-chats.csv",
    "scripts": "desk.py display.py meetup.py move.py plan.py review.py show.py",
    "checklists": "after-event.md before-publishing.md event-checklist.csv event-day.md",
    "references": "commands.md conference.md event-formats.md event-help.md event-sizes.md free-tools.md working-with-facts.md",
    "stages": """01-brief-and-format.md 02-venue-and-date.md 03-speakers-and-partners.md 04-fact-sheet.md
        05-title.md 06-poster.md 07-event-copy.md 08-registration.md 09-approvals.md 10-website.md
        11-event-listings.md 12-distribution.md 13-pitch-lineup.md 14-reminders.md 15-event-day.md
        16-follow-up.md 17-retro.md""",
    "templates": """approval-log.csv backup-plan.md budget.csv campaign.md deal.md distribution-plan.csv
        event-brief.md event-page.md event-plan.md fact-sheet.csv follow-up-calendar.csv handover.md
        host-script.md judge-card.pdf messages.md partner-proposal.md partner-report.md partner-tracker.csv
        permissions.csv pitch-desk.html pitch-lineup.csv promises.csv registration-calculator.md
        registrations.csv retro.md roles.md run-sheet.csv scorecard.md screen-plan.csv speaker-brief.md
        talk.md tech-check.md tracks.csv venue-agreement.md venue-tracker.csv""",
}
REVIEWED = {
    "cover.png": "47ee050385b2d699c028f05975150e50800f651b4c372e953b37fab2ae3e3b1c",
    "judge-card.pdf": "9857c990ac59500b48fded3a5822fbbf57246dcdd3952357f9ecc8fc8ff0d798",
    "event-planner.xlsx": "7d53333b26446706837305a1db5e8e91430b828070ad2db7bc0cb029440e441b",
}
PLACE_HEADER = "id,level,posting_rules,site_timing,name,url,country,city,region,type,audience,free_submission,suggested_days_before,who_can_submit,how_to_submit,watch_out_for,link_checked"


def inventory():
    paths = [base/folder/name for base,group in ((ROOT,PUBLIC),(SKILL,SKILL_FILES))
             for folder,names in group.items() for name in names.split()]
    directories = [p for p in (ROOT/"data/event-places.csv", SKILL/"data/event-places.csv")
                   if p.exists() or p.is_symlink()]
    if len(directories) != 1:
        raise ValueError("Keep only one copy of event-places.csv.")
    paths.extend(directories)
    return sorted(paths)


PRIVATE = re.compile(
    r"[\u2010-\u2015\u2212]|/(?:Users|home|private|var|tmp|Volumes)/[\w.-]+|[A-Za-z]:\\Users\\|~/\."
    r"|[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}|(?:\+\d[\d ()-]{8,}\d)"
    r"|(?:AKIA|ASIA)[A-Z0-9]{16}|(?:gh[pousr]_|github_pat_|sk-|xox[baprs]-|AIza)[\w-]{15,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY|https?://[^/\s]+:[^/\s]+@"
    r"|(?i:\b(?:api[_-]?key|access[_-]?token|password|secret|token|private[_-]?key)[\"']?\s*[:=]\s*[\"']?[^\s\"']{6,}|bearer\s+\S{10,})"
    r"|(?i:\b(?:internal|confidential|sponsor paid|sponsor fee|invoice total|bank account)\b[\s:=#-]*\d)"
    r"|(?:USD|EUR|THB|GEL|(?<![\w$])[$€£])\s*\d{2,}|\b5{3}\b"
    r"|(?i:\b(?:name|contact|speaker|judge|author|owner)\s*:\s*)(?-i:[A-Z][a-z]+ [A-Z][a-z]+)\b"
    r"|[\u0400-\u042f][\u0430-\u044f]+ [\u0400-\u042f][\u0430-\u044f]+"
)


# Review new title-case word pairs in prose, including unlabelled full names.
REVIEWED_PAIRS = set("""Add Today|Claude Code|Filter Action|Founder Meetup|Founders Friday|Google Docs|Google Drive|Google Forms|Google Search|Google Sheets|Google Slides|Mill Hall|Thank Bench|The Loft|The Today|For Claude|Using Claude|Unicorn Embassy|Use Python|Use Tab""".split("|"))


AUTHOR_PAGES = {
    ROOT / "README.md", ROOT / "CREDITS.md", ROOT / "CHANGELOG.md",
    SKILL / "SKILL.md", SKILL / "references/event-help.md", SKILL / "references/event-formats.md",
}


def scan_text(body, path):
    if path == ROOT / "README.md":
        # Only the author's public Markdown email link is intended for release.
        body = body.replace("<yan" + "@nerovny.com>", "<email>")
    if Path(path).suffix in (".md",".html",".json") or Path(path).name == "LICENSE":
        pairs = set(re.findall(r"\b[A-Z][a-z]{2,} [A-Z][a-z]{2,}\b",body))
        if path in AUTHOR_PAGES:
            pairs -= {"Yan Nerovny", "Ask Yan", "Contact Yan", "How Yan", "Send Yan", "Tell Yan"}
        if pairs - REVIEWED_PAIRS:
            raise ValueError(f"Review possible personal name in {path}")
    if PRIVATE.search(body):
        raise ValueError(f"Check punctuation or private data in {path}")


def check_binary(p):
    if p.suffix == ".xlsx":
        import xml.etree.ElementTree as ET
        with ZipFile(p) as book:
            for name in book.namelist():
                if not name.endswith((".xml",".rels")):
                    raise ValueError("Unexpected workbook part")
                xml = ET.fromstring(book.read(name))
                for element in xml.iter():
                    for value in [element.text, *element.attrib.values()]:
                        if value:
                            if element.tag.endswith("}definedName"):
                                value = re.sub(r"\$([0-9]+)", r"\1", value)
                            scan_text(value, p)
    if hashlib.sha256(p.read_bytes()).hexdigest() != REVIEWED.get(p.name):
        raise ValueError(f"Review changed binary and its metadata before release: {p.name}")


# Exact public titles and destinations only. Scan every other cell as usual.
PUBLIC_CALENDARS = {
    ("Добрая" " Афиша" " Тбилиси","https://t.me/charityeventstbilisi"),
    ("Бизнес" " Армения","https://t.me/business_armenia"),
    ("Батуми" " Нетворкинг","https://t.me/batuminetworking"),
    ("Бизнес" " Клуб" " Батуми","https://t.me/businessclubbatumi"),
    ("Беспечный" " Ереван" " Анонсы","https://t.me/easygoing_yerevan"),
}


def verify(paths):
    count = 0
    for p in paths:
        if p.is_symlink() or p.resolve() != p or ROOT not in p.resolve().parents or not p.is_file():
            raise ValueError(f"Unexpected path: {p}")
        if p.suffix in (".png",".gif",".xlsx",".pdf"):
            check_binary(p)
            continue
        body = p.read_text(encoding="utf-8-sig")
        if p.name != "event-places.csv":
            scan_text(body,p)
        if p.suffix == ".json":
            json.loads(body)
        if p.suffix == ".csv":
            rows = list(csv.reader(body.splitlines(), strict=True))
            if p.name == "event-places.csv":
                if not rows or rows[0] != PLACE_HEADER.split(","):
                    raise ValueError("Check event-places.csv header")
                ids = set()
                if len(rows) < 2:
                    raise ValueError("Empty directory")
                for row in rows[1:]:
                    if len(row) != len(rows[0]) or not row[0] or row[0] in ids:
                        raise ValueError("Check directory columns and unique IDs")
                    ids.add(row[0])
                    for col, value in enumerate(row):
                        if col == 4 and (value, row[5]) in PUBLIC_CALENDARS:
                            continue
                        scan_text(value, p)
                    if not row[5].startswith(("https://","http://")) or any(
                            cell.lstrip().startswith(("=","+","-","@")) for cell in row):
                        raise ValueError("Check directory URL and remove formula-like values")
            for n,row in enumerate(rows,1):
                if len(row)!=len(rows[0]):
                    raise ValueError(f"{p}:{n} - check CSV columns")
        if p.suffix != ".md":
            continue
        body = re.sub(r"<!--.*?-->|" + chr(96)*3 + r".*?" + chr(96)*3, "", body, flags=re.S)
        links = re.findall(r"\]\(([^)\s]+)\)", body)
        if p == ROOT / "README.md":
            links.append("#try-a-venue-change")  # Linked from the guide.
        prose = body.replace('`data/event-places.csv`','')
        links += re.findall(r"(?<![\w/(])((?:\.\./)?(?:templates|references|checklists|stages|scripts|data)/[\w.-]+\.(?:md|csv|py|json))\b",prose)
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
                    name = "founder-meetup-kit/"+p.relative_to(ROOT).as_posix()
                elif SKILL in p.parents:
                    name = "founder-meetup/"+p.relative_to(SKILL).as_posix()
                elif p.relative_to(ROOT).as_posix() in ("data/event-places.csv", "downloads/event-planner.xlsx",
                                                       "LICENSE", "CREDITS.md"):
                    name = "founder-meetup/"+p.relative_to(ROOT).as_posix()
                else:
                    continue
                # A fresh checkout should reproduce the release regardless of file dates.
                entry = ZipInfo(name)
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, p.read_bytes(), compress_type=ZIP_DEFLATED)
        with ZipFile(path) as archive:
            if archive.testzip():
                raise ValueError(f"Bad archive: {path}")
        sums.append(hashlib.sha256(path.read_bytes()).hexdigest()+"  "+path.name)
    book=ROOT/"downloads/event-planner.xlsx"
    (dest/book.name).write_bytes(book.read_bytes())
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
