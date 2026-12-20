"""Plan a founder meetup in a private folder. Nothing is sent or published."""
import argparse
import json
import shlex
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
from display import agenda, checks, heading, plain, terminal
from move import move_report
from plan import ROOT, FINISHED, change, local_day, new, pretty, timeline, update
from review import check, inspect
from show import pack, registrations, schedule, starter

FIELDS = "date venue map partners speakers teams deck".split()
EDITS = dict(done="Record a result", undo="Reopen a task", wait="Record a reply you need",
             unwait="Stop waiting", later="Set a new due date", skip="Mark a task as not needed")
COMMANDS = dict(demo="Try a venue change in a temporary folder", new="Start a meetup",
                adopt="Start in a folder with existing notes", today="See today's work and replies",
                next="Find one available task", status="See all tasks and owners",
                change="Update event details and find old copies",
                registrations="Estimate sign-ups for a guest target",
                check="Check local copies and list manual checks",
                **{"review-message":"Check one message and its approval",
                   "run-show":"See the schedule or create one with --start and --end"},
                delay="Try a late start without saving", pack="Print a role's schedule and notes",
                after="Plan the follow-up", close="Check what is still open",
                **EDITS, selftest="Test the local installation")


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(f"{message}. Try {self.prog} --help.")


def parser():
    cli = Parser(description=__doc__, epilog="Start here: python3 %(prog)s demo")
    subs = cli.add_subparsers(dest="command", required=True, metavar="command")
    for name, hint in COMMANDS.items():
        p = subs.add_parser(name, help=hint, description=hint)
        p.add_argument("--json", action="store_true", help="Return data for an agent")
        p.add_argument("--dry-run", action="store_true", help="Preview without saving")
        if name in ("demo","selftest"):
            continue
        if name == "registrations":
            for k in ("target","current","capacity"):
                p.add_argument("--"+k, type=int, required=True,
                               help={"target":"Guests you want", "current":"Sign-ups so far",
                                     "capacity":"Guest seats after crew"}[k])
            p.add_argument("--confirmed", type=int, help="Confirmed seats so far")
            p.add_argument("--rates", required=True, help="Show-up rates, for example 40,50,60")
            continue
        p.add_argument("folder", type=Path, help="Private event folder")
        if name in ("new","adopt","change"):
            for k in FIELDS:
                p.add_argument("--"+k, default=None if name=="change" else "",
                               help={"date":"YYYY-MM-DD", "map":"Map link", "venue":"Room name",
                                     "deck":"Slide version"}.get(k, "Separate names with semicolons"))
        if name in ("new","adopt"):
            p.add_argument("--city", required=True)
            p.add_argument("--tz", required=True, help="Time zone, for example Europe/Lisbon")
            p.add_argument("--modules", default="", help="Choose from talks,pitches,partners,recording")
            p.add_argument("--format", default="meetup", help="Use dinner for a private meal")
        if name in EDITS:
            p.add_argument("task", help='Name from status, for example "Event brief"')
            p.add_argument("--note", default="", help="Evidence, reason or reply needed")
            if name == "wait":
                p.add_argument("--approval", action="store_true", help="Wait for approval")
            else:
                p.set_defaults(approval=False)
            if name == "later":
                p.add_argument("--until", required=True, help="YYYY-MM-DD")
        if name == "review-message":
            p.add_argument("material", help="Message name in event.json")
            p.add_argument("--recipient", required=True)
        if name == "delay":
            p.add_argument("--minutes", type=int, required=True)
        if name == "pack":
            p.add_argument("--role", choices=["host","tech","lead"], required=True)
        if name == "run-show":
            p.add_argument("--start", help="Doors open, e.g. 18:00")
            p.add_argument("--end", help="Room empty, e.g. 20:00")
            p.add_argument("--clear", type=int, help="Pack-up minutes (default 10)")
    return cli


def demo(test):
    args = parser().parse_args(["new", "practice", "--city", "Lakeport", "--date", "2027-03-19",
                                "--tz", "Europe/Lisbon", "--venue", "Mill", "--modules", "talks",
                                "--map", "https://example.org/mill"])
    event = new(args, args.folder)
    event["materials"] = {"invitation": dict(file="invite.md", uses=["venue","map"]),
                          "reminder": dict(file="reminder.txt", uses=["venue"])}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        invite, reminder = folder / "invite.md", folder / "reminder.txt"
        invite.write_text("Meet a founder\nVenue: Mill\nMap: https://example.org/mill")
        reminder.write_text("See you at Mill on Friday!")
        changes = change(event, dict(venue="Loft", map="https://example.org/loft"))
        move_report(event, folder, changes)
        before = check(event, folder)
        invite.write_text("Meet a founder\nVenue: Loft\nMap: https://example.org/loft")
        reminder.write_text("See you at Loft on Friday!")
        for item in event["materials"].values():
            item["stale"] = False
        remaining = check(event, folder)
    if len(changes["matches"]) != 3 or not before or remaining:
        raise ValueError("The practice move failed. Check the local files and run selftest again.")
    if test:
        if not (ROOT/"templates/host-script.md").is_file():
            raise ValueError("Copy the whole skill folder, including the templates.")
        return ["Local installation", "OK: The venue change and host template both work."]
    return ["Lakeport - a fictional founder meetup", "",
            "Fri 12 Mar - one week to go", "  Our venue, Mill, just cancelled. Loft can take us that night.",
            "  Loft confirmed in writing. Our guests still have the old map.", "",
            "Three places still point to Mill",
            *[f"! {h['file']}:{h['line']}  {h['value']}" for h in changes["matches"]],
            "", "Before you tell guests", "[ ] Fix the invitation, map and reminder.",
            "[ ] Check the ticket page, confirmation email and calendar invite.",
            "[ ] Ask the host and speakers to confirm. Check who got an alert.",
            "", "Draft for guests - nothing sent", *["  " + s for s in changes["draft"].splitlines()],
            "", "After the edits", "OK: Both local files now point to Loft. No old address or map left.",
            "", "Start yours: replace demo with new ../night --city Oslo --tz Europe/Oslo"]

def save(path, event, raw):
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        json.dump(event, f, indent=2, ensure_ascii=False)
    try:
        if path.is_symlink() or path.read_bytes() != raw:
            raise ValueError("The file changed. Run status and check the latest version before retrying.")
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def run(a, data):
    cmd = a.command
    if cmd == "registrations":
        try:
            rates = list(map(int, a.rates.split(",")))
        except ValueError:
            raise ValueError("Enter whole percentages like --rates 40,50,60.")
        return registrations(a.target, rates, a.current, a.capacity, a.confirmed, data)
    if cmd in ("demo","selftest"):
        return demo(cmd == "selftest")
    folder = a.folder.resolve()
    path = folder / "event.json"
    arg = shlex.quote(str(a.folder))
    if path.is_symlink():
        raise ValueError("Use a local event.json file inside the event folder, not a link.")
    if cmd in ("new","adopt"):
        if path.exists():
            raise ValueError(f"This event already exists. Run today {arg} to continue.")
        if cmd == "adopt" and not folder.is_dir():
            raise ValueError(f"Choose an existing folder or use new {arg}.")
        if cmd == "new" and folder.exists() and any(folder.iterdir()):
            raise ValueError(f"Choose an empty folder or use adopt {arg} to keep the existing files.")
        event = new(a, folder)
        today = local_day(event)
        rows = timeline(event, "next", today)
        data.update(file=str(a.folder/"event.json"), tasks=rows)
        lines = [f"Meetup in {event['city']} - {pretty(event['facts']['date'])}",
                 "  Event file: " + data["file"]]
        if cmd == "adopt":
            event["existing"] = sorted(p.name for p in folder.iterdir() if p.is_file())
            data["existing"] = event["existing"]
            lines += ["", "Review these files before marking tasks done", *["  " + name for name in event["existing"]]]
        lines += ["", "Start here", "[ ] " + rows[0]["action"],
                  f'  When agreed: done {arg} "Event brief" --note "What you agreed"',
                  f"  Each day: today {arg}", f"  Plan the evening: run-show {arg} --start 18:00 --end 20:00"]
        if not a.dry_run:
            folder.mkdir(parents=True, exist_ok=True)
            with path.open("x", encoding="utf-8") as f:
                json.dump(event, f, indent=2, ensure_ascii=False)
        return lines
    if not path.is_file():
        raise ValueError(f"No event.json in {arg}. Pick your event folder or run new {arg} --city Oslo --tz Europe/Oslo.")
    raw = path.read_bytes()
    event = json.loads(raw)
    if event["schema_version"] != 2:
        raise ValueError("Use a version 2 event.json. Start a new folder and copy confirmed details.")
    today = local_day(event)
    data.update(event=event["id"], date=event["facts"]["date"], today=today.isoformat(),
                city=event["city"], timezone=event["timezone"])
    if cmd in ("today","status","next","after"):
        rows = timeline(event, cmd, today)
        data["tasks"] = rows
        lines = agenda(cmd, rows, today, event)
        if cmd == "after":
            lines += ["", f"  Save delivery proof in event.json. Then run close {arg}."]
        return lines
    if cmd in ("check","close","review-message"):
        if cmd == "review-message":
            errors, version = inspect(event, folder, a.material, a.recipient)
            if version is None:
                errors.append("BLOCKED: Choose a local message file under materials.")
            data["version"] = version
            lines = [f"Message review - {a.material} for {a.recipient}"]
            if version:
                lines.append("  Version: " + version)
            success = "The recorded approval matches this version. Nothing sent."
        else:
            errors = check(event, folder, cmd=="close")
            lines = [("Closing checks" if cmd == "close" else "File checks") + " - " + heading(event)]
            success = "No issues found in the local records checked."
        data.update(issues=errors)
        return lines + checks(errors, success)
    if cmd in ("run-show","delay","pack"):
        create = cmd == "run-show" and any(v is not None for v in (a.start,a.end,a.clear))
        if create:
            if event["show"]:
                raise ValueError("A schedule already exists. Edit show in event.json, then run run-show without times.")
            event["show"] = starter(a.start, a.end, 10 if a.clear is None else a.clear, event["modules"])
        if not event["show"] or not event["show"].get("blocks"):
            raise ValueError(f"Create your first plan: run-show {arg} --start 18:00 --end 20:00")
        delay = getattr(a, "minutes", 0)
        label = {"pack":getattr(a, "role", "").title()+" notes", "delay":f"Starting {delay} min late",
                 "run-show":"Evening plan"}[cmd]
        lines = [label + " - " + heading(event), f"  {event['show']['version']} - {event['timezone']}"]
        lines += schedule(event["show"], delay, data)
        if cmd == "pack":
            lines += pack(event, a.role, data)
        if create:
            lines += ["", "  Edit times and add crew and cues under show in event.json.",
                      f"  Host notes: pack {arg} --role host"]
            if not a.dry_run:
                save(path, event, raw)
        return lines
    if cmd == "change":
        changes = change(event, {k:getattr(a,k) for k in FIELDS})
        local_day(event)
        data.update(changes=changes, date=event["facts"]["date"])
        lines = move_report(event, folder, changes)
        if not changes:
            return lines
        if "date" in changes["old"]:
            data["tasks"] = timeline(event, "next", today)
            lines += ["", *agenda("next", data["tasks"], today, event)]
    else:
        task = update(event, a)
        data["task"] = task
        lines = [task["title"] + " - " + task["status"]]
        if task.get("until"):
            lines.append("  Due " + pretty(task["until"]))
        if task.get("note"):
            lines.append("  " + task["note"])
        if task["status"] in FINISHED:
            lines += ["", *agenda("next", timeline(event, "next", today), today, event)]
    if not a.dry_run:
        save(path, event, raw)
    return lines

def main():
    data = {}
    try:
        args = parser().parse_args()
        data.update(command=args.command, dry_run=args.dry_run)
        lines = run(args, data)
        code = int(any(s.startswith("BLOCKED:") for s in data.get("issues", lines)))
        if args.dry_run:
            lines = ["Preview - nothing saved", "", *lines]
        result = plain(lines)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, OverflowError) as exc:
        if isinstance(exc, json.JSONDecodeError):
            message = f"Fix event.json at line {exc.lineno}, column {exc.colno}: {exc.msg}."
        elif isinstance(exc, KeyError):
            message = f"Check the field {exc} in event.json. See the examples in the command guide."
        elif isinstance(exc, OSError):
            message = f"Check the folder path and file permissions: {exc}."
        elif isinstance(exc, ValueError):
            message = str(exc)
        else:
            message = "Check dates, task names and the show format in event.json against the command guide."
        result, code = ["Could not finish", "! " + message], 2
        data = {"error":message}
    if "--json" in sys.argv[1:]:
        print(json.dumps(dict(code=code, lines=result, **data)))
    else:
        print(terminal(result))
    return code


if __name__ == "__main__":
    sys.exit(main())
