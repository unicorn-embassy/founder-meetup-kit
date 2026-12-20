"""Check declared dependencies, not the truth of arbitrary prose."""
import hashlib
import json
import re
from datetime import date
from urllib.parse import urlsplit

from show import schedule
from plan import title
from move import TEXT, matches, scan


def inspect(event, root, name, recipient=None):
    if name not in event["materials"]:
        raise ValueError("Choose a message listed under materials in event.json.")
    item = event["materials"][name]
    lines = []
    facts = {k:event["facts"][k] for k in item["uses"]}
    snapshot = {k:v for k,v in item.items() if k not in ("approved","stale")}
    snapshot["facts"] = facts
    for key, value in facts.items():
        if not value:
            lines.append("BLOCKED: set --" + key + " with change")
    for who in item.get("includes", []):
        if event.get("permissions", {}).get(who, {}).get(name) != "yes":
            lines.append("BLOCKED: get permission before sharing - no release for " + who)
    if item.get("external"):
        if not item.get("verified") or item.get("stale"):
            lines.append("NOT CHECKED: check the live version and record proof in verified")
        return lines, None
    for filename in [item["file"], *item.get("attachments", [])]:
        path = (root / filename).resolve()
        if not path.is_relative_to(root.resolve()) or not path.is_file():
            lines.append("BLOCKED: put this file inside the event folder: " + filename)
            continue
        with path.open("rb") as stream:
            snapshot.setdefault("_files", {})[filename] = hashlib.file_digest(stream, "sha256").hexdigest()
        if path.suffix.lower() not in TEXT:
            continue
        body = path.read_text(encoding="utf-8-sig")
        for i, line in enumerate(body.splitlines(), 1):
            where = f"BLOCKED: {filename}:{i} "
            if re.search(r"\{\{|\[[^]]+\](?!\()|\b(?:TBD|TODO)\b", line):
                lines.append(where + "fill in the unfinished text")
            label, _, value = line.partition(": ")
            key = label.lower()
            if ": " in line and key in facts and value.strip() != str(facts[key]):
                lines.append(where + "wrong " + key + " - use " + (facts[key] or "a confirmed value"))
            for record in event["history"]:
                if key not in facts or ": " not in line:
                    for field, _ in matches(line, record.get("old", {}), event["facts"]):
                        lines.append(where + "old " + field + " - update it or label the earlier date.")
            if key == "weekday" and facts.get("date"):
                if value != date.fromisoformat(facts["date"]).strftime("%A"):
                    lines.append(where + "use " + date.fromisoformat(facts["date"]).strftime("%A"))
            if key in ("attendance", "registrations") and not item.get("count_source"):
                lines.append(where + "add count_source to the record")
            if key == "attendance" and value.isdigit() and not item.get("counted"):
                lines.append(where + "label this as an estimate or record a door count")
            if key in ("map","link") and (urlsplit(value).scheme not in ("https","http") or not urlsplit(value).hostname):
                lines.append(where + "check URL")
    if item.get("stale"):
        lines.append("BLOCKED: review the new version, then set stale to false in event.json")
    if recipient is not None:
        if not recipient or item.get("recipient") != recipient:
            lines.append("BLOCKED: wrong recipient - check the recipient in event.json")
        for field in ("sender","channel","time","context","decision"):
            if not str(item.get(field) or "").strip():
                lines.append("BLOCKED: add " + field + " to the message record")
        if item.get("decision") != "yes":
            lines.append("BLOCKED: no decision - confirm this offer with the organizer")
        if item.get("delivery") in ("sent","unknown"):
            lines.append("BLOCKED: check prior delivery before any retry")
    version = hashlib.sha256(json.dumps(snapshot,sort_keys=True).encode()).hexdigest()
    if item.get("approved") and item["approved"] != version:
        lines.append("BLOCKED: approval expired - ask again for this version")
    if recipient is not None and not item.get("approved"):
        lines.append("BLOCKED: ask for send approval before recording this version")
    return lines, version


def check(event, root, close=False):
    out = []
    for name in event["materials"]:
        errors, _ = inspect(event, root, name)
        out.extend(f"{line} ({name})" for line in errors)
    # Include loose copies too, even if the organizer never registered them.
    declared = {item.get("file") for item in event["materials"].values()}
    previous = [r["old"] for r in event["history"] if r.get("old")]
    for old in previous:
        hits, skipped = scan(root, old, event["facts"])
        for h in hits:
            level = "BLOCKED" if h["file"] in declared else "REVIEW"
            where = f"{level}: {h['file']}:{h['line']} "
            if not any(line.startswith((where+"wrong "+h["field"], where+"old "+h["field"])) for line in out):
                out.append(where + "old " + h["field"] + " - check this copy.")
        out.extend("NOT CHECKED: read this file by hand: " + p for p in skipped)
    if not event["materials"]:
        out.append("NOT CHECKED: add files under materials in event.json to check them")
    if not event["facts"]["date"] or not event["facts"]["venue"]:
        out.append("BLOCKED: set --date and --venue with change")
    if event["show"]:
        out.extend(s for s in schedule(event["show"]) if s.startswith(("BLOCKED","NOT CHECKED")))
    if close:
        if "public" in event["modules"] and event["registration_open"] is not False:
            out.append("BLOCKED: check that all listings are closed, then set registration_open to false")
        for promise in event.get("promises", []):
            if not promise.get("proof") or not promise.get("delivered"):
                out.append("BLOCKED: record delivery and proof for outstanding item: " + promise["item"])
        for key,task in event["tasks"].items():
            if task["status"] not in ("Done","Not needed"):
                out.append("REVIEW: open task - " + title(key))
    return list(dict.fromkeys(out))
