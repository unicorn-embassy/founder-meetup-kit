"""State transitions for one event. No network or account access."""
import json
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = Path(__file__).resolve().parents[1]
FINISHED = {"Done", "Not needed"}
MODULES = {"talks", "partners", "pitches", "recording"}


def new(args, path):
    modules = set(filter(None, (m.strip() for m in args.modules.split(","))))
    if not modules <= MODULES:
        raise ValueError("Unknown modules: " + ", ".join(modules - MODULES) + ". Choose talks, partners, pitches or recording.")
    if args.format != "dinner" or modules:
        modules.add("public")
    tasks = SPECS.values()
    facts = {k: getattr(args, k) for k in ("date", "venue", "map", "speakers", "partners", "teams", "deck")}
    return dict(schema_version=2, id=path.name, city=args.city, timezone=args.tz,
                format=args.format, modules=sorted(modules), facts=facts,
                tasks={t["id"]: {"status": "Not started", "owner": t["owner"]}
                       for t in tasks if t["when"] in modules | {"all"}},
                materials={}, history=[], show=None, registration_open=None)


SPECS = {t["id"]: t for t in json.loads((ROOT / "data/tasks.json").read_text())}


def parse_date(value):
    try:
        day = date.fromisoformat(value)
        if day.isoformat() == value:
            return day
    except ValueError:
        pass
    raise ValueError("Use a real date in YYYY-MM-DD format, for example 2027-03-19.")


def pretty(value):
    if not value:
        return "Date open"
    day = parse_date(value) if isinstance(value, str) else value
    return f"{day:%a} {day.day} {day:%b}"


def local_day(event):
    if event["facts"]["date"]:
        parse_date(event["facts"]["date"])
    try:
        return datetime.now(ZoneInfo(event["timezone"])).date()
    except (ZoneInfoNotFoundError, ValueError):
        raise ValueError("Choose a time zone on this computer, for example Europe/Lisbon or UTC.")


def title(key):
    return SPECS[key]["title"]


def timeline(event, mode, today):
    tasks = event["tasks"]
    when = event["facts"]["date"]
    rows = []
    for key, spec in SPECS.items():
        if key not in tasks:
            continue
        task = tasks[key]
        status = task["status"]
        if status in FINISHED and mode != "status":
            continue
        due = parse_date(when) + timedelta(days=spec["offset"]) if when else None
        if task.get("until"):
            due = parse_date(task["until"])
        waiting = status.startswith("Waiting")
        blockers = [k for k in spec["needs"] if k in tasks and tasks[k]["status"] not in FINISHED]
        if mode == "after" and spec["offset"] < 0 and key != "campaign":
            continue
        if mode in ("today", "next"):
            if not waiting and blockers:
                continue
            if mode == "next" and waiting:
                continue
            if not waiting and not when and spec["offset"] >= 0:
                continue
            if not waiting and due and due > today:
                if task.get("until") or mode == "today" or spec["offset"] >= 0:
                    continue
        rows.append(dict(id=key, title=title(key), owner=task["owner"], status=status,
                         due=due.isoformat() if due else None, overdue=bool(due and due < today and status not in FINISHED),
                         action=spec["result"], note=task.get("note", ""), waiting=waiting,
                         blocked_by=blockers if status not in FINISHED else [], approval=spec["approval"]))
    rows.sort(key=lambda row: row["due"] or "")
    return rows[:1] if mode == "next" else rows


def update(event, args):
    key, cmd = args.task, args.command
    names = {title(k).casefold(): k for k in event["tasks"]}
    key = names.get(key.casefold(), key)
    if key not in event["tasks"]:
        raise ValueError('Run status and use a task name in quotes, for example "Event brief".')
    task = event["tasks"][key]
    if cmd in ("done", "skip", "wait", "later") and not args.note.strip():
        raise ValueError("Add --note with evidence, a reason or the reply you need.")
    status = task["status"]
    if cmd == "unwait" and not status.startswith("Waiting"):
        raise ValueError(f"{title(key)} is not waiting. Run status to see open requests.")
    if status in FINISHED and cmd != "undo":
        raise ValueError(f'Run undo on "{title(key)}" first.')
    if cmd == "done":
        for dep in SPECS[key]["needs"]:
            if dep in event["tasks"] and event["tasks"][dep]["status"] not in FINISHED:
                raise ValueError(f'Finish or skip "{title(dep)}" first.')
        if key == "room" and not all(event["facts"][k] for k in ("date", "venue")):
            raise ValueError("Set --date and --venue with change first.")
    task.pop("until", None)
    if cmd == "later":
        task["until"] = parse_date(args.until).isoformat()
    waiting = "Waiting for approval" if args.approval else "Waiting for information"
    task.update(status={"done":"Done", "skip":"Not needed", "wait":waiting,
                        "later":"In progress", "unwait":"Not started", "undo":"Not started"}[cmd],
                note=args.note)
    event["history"].append(dict(action=cmd, task=key, **task))
    return dict(id=key, title=title(key), **task)


def change(event, changes):
    facts = event["facts"]
    old = {k:facts[k] for k,v in changes.items() if v is not None and facts[k] != v}
    if not old:
        return {}
    if "venue" in old and changes.get("map") is None and facts["map"]:
        old["map"] = facts["map"]
        changes["map"] = ""
    facts.update({k:changes[k] for k in old})
    event["history"].append(dict(action="change", old=old))
    reopened, materials = [], []
    for key, task in event["tasks"].items():
        affected = set(old).intersection(SPECS[key]["uses"])
        if affected and (task["status"] == "Done" or task["status"].startswith("Waiting")):
            event["history"][-1].setdefault("previous_tasks", {})[key] = task.copy()
            reopened.append(key)
            task.update(status="In progress", note="Check again: " + ", ".join(sorted(affected)) + " changed.")
    for name, item in event["materials"].items():
        if set(old).intersection(item["uses"]):
            item.pop("approved", None)
            item.pop("verified", None)
            item["stale"] = True
            materials.append(name)
    if old.keys() & {"date","venue","teams","deck","partners","speakers"} and event["show"]:
        event["show"]["stale"] = True
    return dict(old=old, new={k:facts[k] for k in old}, reopened=reopened, materials=materials)
