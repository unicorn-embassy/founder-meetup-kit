"""Room timing and registration maths. All times are local, same day."""
from datetime import datetime


def registrations(target, rates, current, capacity, confirmed, data):
    if min(target, capacity) < 1 or current < 0 or (confirmed is not None and not 0 <= confirmed <= current):
        raise ValueError("Use positive targets and seats. Confirmed must be between 0 and current sign-ups.")
    if len(rates) != 3 or sorted(set(rates)) != rates or not 0 < rates[0] < rates[-1] <= 100:
        raise ValueError("Use three rising percentages from 1 to 100, for example --rates 40,50,60.")
    data.update(target=target, capacity=capacity, current=current, confirmed=confirmed, scenarios=[])
    lines = [f"Registration plan - aim for {target} guests",
             f"  {current} signed up. Guest seats: {capacity}. Confirmed: {confirmed if confirmed is not None else 'unknown'}.",
             "", "  Show up    Sign-ups needed    Still needed    Guests so far (est.)"]
    for rate in rates:
        need = (target * 100 + rate - 1) // rate
        gap, expected = max(0, need-current), (current*rate+50)//100
        data["scenarios"].append(dict(rate=rate, needed=need, remaining=gap, expected=expected))
        lines.append(f"  {rate:>6}%{need:>19}{gap:>16}{expected:>24}")
    if current > capacity or target > capacity or any(r["needed"] > capacity for r in data["scenarios"]):
        lines += ["", "REVIEW: Check confirmed seats and use a waitlist above the seat limit."]
    if confirmed is not None and confirmed > capacity:
        lines.append("BLOCKED: Confirmed seats exceed capacity. Stop bookings and arrange more space.")
    return lines


def minutes(value):
    try:
        v = datetime.strptime(value, "%H:%M")
    except (ValueError, TypeError):
        raise ValueError("Use local time in HH:MM format, for example 18:30.")
    return v.hour * 60 + v.minute


def clock(n):
    return f"{n//60:02}:{n%60:02}"


def starter(start, end, clear, modules):
    if not start or not end:
        raise ValueError("Give both times: --start 18:00 --end 20:00. Include pack-up time.")
    total = minutes(end) - minutes(start) - clear
    if clear < 0 or total < 20:
        raise ValueError("Allow 20 minutes or more on the same day plus --clear minutes for pack-up.")
    intro = min(10, total // 5)
    pairs = min(15, (total - intro - 5) // 2)
    parts = [("Welcome", intro), ("Meet in pairs", pairs)]
    remaining = total - intro - pairs - 5
    for module, label, length in [("talks", "Talk and questions", 20), ("pitches", "Pitches and questions", 30)]:
        if module in modules:
            if remaining < length + 5:
                raise ValueError("Allow more time for talks or pitches, or set custom blocks under show in event.json.")
            parts.append((label, length))
            remaining -= length
    parts += [("Open conversation", remaining), ("Thanks and goodbyes", 5)]
    return dict(version="Draft 1", start=start, end=end, clear=clear,
                blocks=[dict(name=name, minutes=n, crew={}) for name,n in parts])


def schedule(show, delay=0, data=None):
    if not show or not show.get("blocks"):
        return ["BLOCKED: Create a schedule first. Run run-show with --start 18:00 --end 20:00."]
    start = minutes(show["start"]) + delay
    end = minutes(show["end"])
    if delay < 0 or show["clear"] < 0:
        raise ValueError("Use zero or more minutes for the delay and pack-up.")
    page, rows, lines = 1, [], []
    if show.get("stale"):
        lines.append("BLOCKED: Check timing and the PDF after the change. Update the version and clear show.stale.")
    for block in show["blocks"]:
        length, count = block.get("minutes", 0), block.get("pages", 0)
        if "pitch" in block:
            n = block["pitch"]
            if n < 1 or block["talk"] < 1 or min(block["questions"], block["switch"], block["judges"], block["spares"]) < 0:
                raise ValueError("Give each team at least one minute. Use zero or more for other counts and times.")
            length = n * (block["talk"] + block["questions"]) + (n-1)*block["switch"]
            lines.append(f"  Print {n*block['judges']+block['spares']} scorecards including spares.")
        if length <= 0 or count < 0:
            raise ValueError("Use positive minutes and zero or more pages for " + block["name"])
        crew = block["crew"]
        if len(set(crew.values())) != len(crew):
            lines.append("BLOCKED: Fix the double booking in " + block["name"] + ". Assign one job per person.")
        if block.get("at") and start != minutes(block["at"]):
            lines.append(f"BLOCKED: {block['name']} must start at {block['at']}. Adjust earlier blocks.")
        pages = f"{page}-{page+count-1}" if count > 1 else str(page) if count else ""
        rows.append(dict(start=clock(start), end=clock(start+length), name=block["name"],
                         crew=crew, pages=pages, cue=block.get("cue", "")))
        page += count
        start += length
    left = end - start - show["clear"]
    if data is not None:
        data.update(blocks=rows, version=show["version"], pages=page-1, spare=left,
                    clear=show["clear"], empty_by=clock(end))
    width = max(5, max(len(row["name"]) for row in rows))
    lines += ["", f"  Time           {'Plan':<{width}}  " + ("Slides" if page > 1 else "")]
    previous = None
    for row in rows:
        lines.append(f"  {row['start']} - {row['end']}  {row['name']:<{width}}  {row['pages']}".rstrip())
        if row["crew"] and row["crew"] != previous:
            lines.append("                 " + ", ".join(f"{k}: {v}" for k,v in row["crew"].items()))
            previous = row["crew"]
        if row["cue"]:
            lines.append("                 " + row["cue"])
    lines += ["", f"  Pack up: {show['clear']} min. Leave by {clock(end)}. Spare: {max(0,left)} min."]
    if page > 1:
        lines.append(f"  Check all {page-1} slides on both laptops.")
    if left < 0:
        lines.append(f"BLOCKED: The plan runs over by {-left} min. Cut optional items first.")
    return lines

def pack(event, role, data):
    rows = data["blocks"]
    lines = [""]
    if role == "host":
        lines += ["At the door", '  "Hi! Who would you like to meet tonight?"',
                  "  Ask both people before you introduce them. Find the exits and quiet seats.",
                  "", "Welcome", '  "Tell your neighbor what you are working on and ask one question."']
        if "talks" in event["modules"]:
            lines += ["", "Before each talk", "  Check the name and topic. Pass the mic. Save time for one question."]
        for block in event["show"]["blocks"]:
            if "pitch" in block:
                lines += ["", block["name"],
                          f"  {block['talk']} min per pitch, {block['questions']} min for all questions.",
                          "  Start the timer on the first word. Give each team its notes in private."]
        lines += ["", f"At {clock(max(minutes(rows[0]['start']), minutes(rows[-1]['end'])-10))} - ten minutes left",
                  '  "If you want to stay in touch, now is a good time to swap details."',
                  f"  Thank the crew. Ask guests to leave by {rows[-1]['end']}."]
    elif role == "tech":
        lines += ["Before doors", "[ ] Open the slides offline on both laptops. Check the first and last pages.",
                  "[ ] Test both mics from the last row. Check the clicker and backup cable.",
                  "[ ] Scan each code with a phone. Keep short links on paper."]
        if "recording" in event["modules"]:
            lines.append("[ ] Check consent. Make a test recording and play it back.")
        lines += ["", "If the screen fails", "  Switch to the backup laptop. Give the host the paper notes."]
    else:
        lines += ["Before doors", "[ ] Name a backup lead. Check the entrance, exits and seat limit.",
                  "[ ] Agree who counts guests and who can cut a late item.",
                  "", "Before you leave", "[ ] Return equipment. Record actual times and guest count.",
                  "[ ] List missing files, promises and who will follow up."]
    return lines
