import hashlib
import json
import shutil
import unittest

import test_workflows as cases


class ReleaseFlows(unittest.TestCase):
    setUp = cases.Workflows.setUp
    cli = cases.Workflows.cli
    payload = cases.Workflows.payload
    create = cases.Workflows.create
    save = cases.Workflows.save
    ready = cases.Workflows.ready
    launch = ("check", "event", "--launch")
    review = ("review-message", "event", "mail", "--recipient", "A")
    final = ("pack", "event", "--role", "lead", "--final")

    def event(self):
        return json.loads(self.file.read_text())

    def done(self, *tasks):
        for key in tasks:
            self.cli("done", "event", key, "--note", "Lead checked the new plan")

    def message(self, d, text, **extra):
        (self.file.parent/"mail.txt").write_text(text)
        d["materials"]["mail"] = dict(file="mail.txt", uses=[], recipient="A", sender="Host",
            channel="mail", context="Guest update", time="12:00", decision="yes", **extra)
        self.save(d)
        d["materials"]["mail"]["approved"] = self.payload(*self.review,status=1)["version"]
        self.save(d)

    def moved(self, **changes):
        d = self.ready()
        d["facts"].update(date="2026-12-30",start="18:00")
        d["modules"].append("partners")
        d["tasks"]["partner"] = dict(owner="Lead",status="Done",note="Agreed")
        self.save(d)
        args = [arg for k,v in changes.items() for arg in ("--"+k,v)]
        self.cli("change","event",*args,"--capacity","40","--confirmed","40","--held","0","--offers","0")
        e = self.event()
        e["manual_checks"] = {"platform":dict(by="Lead",date="2026-12-20",proof="Checked alerts")}
        e["materials"] = d["materials"]
        self.save(e)
        self.done("room","page","speakers","partner","media","launch")
        self.assertTrue(self.payload(*self.launch)["can_launch"])
        return self.event()

    def test_reopen_after_reconfirmation(self):
        d = self.moved(venue="Dock",date="2099-12-31")
        for key in ("media","speakers","partner"):
            with self.subTest(key=key):
                self.save(d)
                self.cli("undo","event",key)
                today = self.payload("today","event")
                self.assertIn(key,[t["id"] for t in today["tasks"] if t["recheck"]])
                self.assertNotIn("Nothing due today"," ".join(today["lines"]))
                self.assertFalse(self.payload(*self.launch,status=1)["can_launch"])
                self.cli("later","event",key,"--until","2099-12-25","--note","Check again")
                self.assertTrue(any(t["id"] == key for t in self.payload("today","event")["tasks"]))
                self.cli("skip","event",key,"--note","Later",status=2)
                self.done(key)
                self.assertTrue(self.payload(*self.launch)["can_launch"])
        self.cli("undo","event","Event brief")
        self.assertFalse(self.payload(*self.launch,status=1)["can_launch"])
        self.cli("done","event","Invitations","--note","Try again",status=2)

    def test_launch_then_undo_room(self):
        self.moved(venue="Dock",date="2099-12-31")
        self.cli("undo","event","room")
        self.assertFalse(self.payload(*self.launch,status=1)["can_launch"])
        self.assertNotEqual(self.event()["tasks"]["launch"]["status"],"Done")

    def test_smaller_room_after_page_recheck(self):
        d = self.ready()
        self.cli("change","event","--venue","Dock","--capacity","32","--confirmed","40",
                 "--held","0","--offers","0")
        e = self.event()
        e["materials"] = d["materials"]
        e["manual_checks"] = {"platform":dict(by="Lead",date="2026-12-20",proof="Checked alerts")}
        self.save(e)
        self.done("room","speakers","media","page")
        launch = self.payload(*self.launch,status=1)
        self.assertEqual(launch["seats"]["deficit"],8)
        self.assertEqual(len(launch["issues"]),1)
        self.cli("run-show","event")
        self.assertIn("short by 8",self.cli("pack","event","--role","lead",status=1))

    def test_calendar_content(self):
        d = self.moved(date="2026-12-31",start="18:30")
        line = "DTSTART;TZID=Europe/Oslo:20261230T180000"
        mail = "From: Host\nTo: Guest\nSubject: Invitation\nMIME-Version: 1.0\n\n"
        for name,body in [("calendar.ICS",line),("calendar.txt",line),
                          ("mail.md",mail+line),("note.md",mail+"Updated invitation")]:
            with self.subTest(name=name):
                f = self.file.parent/name
                f.write_text(body)
                e = json.loads(json.dumps(d))
                e["materials"]["file"] = dict(file=name,uses=[],includes=[])
                self.message(e,"See you there",attachments=[name])
                out = self.cli(*self.review,status=1)
                self.assertIn("manual_checks",out)
                self.assertIn(name,self.cli(*self.launch,status=1))
                if line in body:
                    self.assertIn("old date",out)
                f.unlink()
                self.save(d)
                (self.file.parent/"mail.txt").unlink()

    def test_updated_mail_after_manual_check(self):
        d = self.moved(date="2026-12-31",start="18:30")
        file = self.file.parent/"guest.md"
        file.write_text("From: Host\nSubject: New date\nDate: Sun, 20 Dec 2026 11:00:00 +0000\n\n"
                        "DTSTART;TZID=Europe/Oslo:20261231T183000")
        d["materials"]["copy"] = dict(file=file.name,uses=["date"],includes=[])
        d["manual_checks"][file.name] = dict(by="Lead",date="2026-12-20",proof="Checked",
                                             version=hashlib.sha256(file.read_bytes()).hexdigest())
        self.message(d,"Please use this update",attachments=[file.name],promises_seat=False)
        self.cli(*self.review)
        self.assertTrue(self.payload(*self.launch)["can_launch"])
        file.write_text(file.read_text().replace("183000","184500"))
        self.assertIn("manual_checks",self.cli(*self.review,status=1))

    def test_promises_renamed(self):
        shutil.copytree(cases.ROOT/"examples/lakeport",self.file.parent)
        d = self.event()
        d.pop("promises")
        self.save(d)
        f = self.file.parent/"promises.csv"
        f.write_text("partner_id,promise_id,promise,owner,due_date,status,live_link_or_file,delivered_to_partner_on\n"
                     "P,C3,Photos,Camera,2027-03-22,waiting,,\n")
        self.assertIn("Photos",self.cli("after","event"))
        f.rename(f.with_name("promises-2027.csv"))
        self.assertFalse(self.payload("close","event","--strict",status=1)["can_close"])
        self.assertIn("promises.csv", self.cli("after","event"))
        self.assertNotIn("All tasks",self.cli("after","event"))
        d = self.event()
        d["promise_log"] = "promises-2027.csv"
        self.save(d)
        self.assertIn("Photos",self.cli("after","event"))
        d["no_promises"] = "No commitments"
        self.save(d)
        self.cli("close","event","--strict",status=1)

    def test_unselected_log_alongside_json(self):
        shutil.copytree(cases.ROOT/"examples/lakeport",self.file.parent)
        log = self.file.parent/"promises-2027.csv"
        log.write_text("partner_id,promise_id,promise,owner,due_date,status,live_link_or_file,delivered_to_partner_on\n"
                       "P,C3,Photos,Camera,2027-03-22,waiting,,\n")
        self.assertIn("promise_log",self.cli("close","event","--strict",status=1))

    def test_legacy_receipt_does_not_replace_missing_log(self):
        shutil.copytree(cases.ROOT/"examples/lakeport",self.file.parent)
        log = self.file.parent/"promises.csv"
        log.write_text("partner_id,promise_id,promise,owner,due_date,status,live_link_or_file,delivered_to_partner_on\n"
                       "P,C3,Photos,Camera,2027-03-22,waiting,,\n")
        self.cli("close","event","--strict",status=1)
        self.assertEqual(self.event()["promise_log"],log.name)
        log.rename(log.with_name("promises-2027.csv"))
        self.assertIn("Missing promise log",self.cli("after","event"))
        self.cli("close","event","--strict",status=1)

    def test_partner_without_log(self):
        shutil.copytree(cases.ROOT/"examples/lakeport",self.file.parent)
        d = self.event()
        d.pop("promises")
        self.save(d)
        self.cli("close","event","--strict",status=1)
        d["no_promises"] = "Both sides confirmed no commitments"
        self.save(d)
        self.assertTrue(self.payload("close","event","--strict")["can_close"])

    def test_copy_with_conflicting_permissions(self):
        d = self.ready()
        clip = self.file.parent/"clip.mp4"
        clip.write_bytes(b"practice video")
        copy = self.file.parent/"copy.mp4"
        shutil.copyfile(clip,copy)
        digest = hashlib.sha256(clip.read_bytes()).hexdigest()
        d["materials"]["film"] = dict(file=clip.name,uses=[],includes=["A"])
        d["permissions"] = {"A":{"film":"no","copy":dict(decision="yes",version=digest)}}
        d["manual_checks"] = {p.name:dict(date="2026-12-20",by="Lead",proof="Viewed",version=digest)
                              for p in (clip,copy)}
        for people in ([],["A"]):
            with self.subTest(people=people):
                d["materials"]["copy"] = dict(file=copy.name,uses=[],includes=people)
                self.message(d,"Here is the clip",attachments=[copy.name])
                self.assertIn("no release",self.cli("check","event",status=1))
                self.assertIn("conflict",self.cli(*self.review,status=1))
        d["permissions"]["A"]["film"] = d["permissions"]["A"]["copy"]
        self.message(d,"Here is the clip",attachments=[copy.name])
        self.cli(*self.review)

    def test_seat_approval(self):
        d = self.ready()
        self.message(d,"Your seat is confirmed.")
        self.cli(*self.review)
        self.cli("change","event","--capacity","32","--confirmed","40","--held","0","--offers","0")
        self.assertIn("short by 8",self.cli(*self.launch,status=1))
        out = self.cli(*self.review,status=1)
        self.assertIn("short by 8",out)
        self.assertIn("expired",out)
        self.message(self.event(),"Your seat is confirmed.",promises_seat=True)
        self.assertIn("short by 8",self.cli(*self.review,status=1))
        self.message(self.event(),"The venue changed. Please wait for an update.",promises_seat=False)
        self.cli(*self.review)

    def test_open_entry_cannot_promise_a_chair(self):
        self.ready()
        self.cli("change","event","--capacity","40","--confirmed","80","--held","0","--offers","0",
                 "--seating","standing","--venue-limit","55")
        self.message(self.event(),"Your seat is confirmed.",promises_seat=True)
        self.assertIn("Standing",self.cli(*self.review,status=1))

    def test_count_reduction(self):
        self.ready()
        self.cli("change","event","--capacity","32")
        args = ("change","event","--capacity","32","--confirmed","32","--held","0","--offers","0")
        self.cli(*args,status=2)
        self.assertEqual(self.event()["seats"]["confirmed"],40)
        self.cli(*args,"--note","Eight cancellations confirmed")
        log = self.event()["history"][-1]
        self.assertEqual((log["before"]["confirmed"],log["after"]["confirmed"]),(40,32))
        self.assertIn("cancellations",log["note"])
        self.assertTrue(self.payload(*self.launch)["can_launch"])

    def test_invitations_warning(self):
        d = self.ready()
        d["materials"]["tickets"].pop("entry")
        self.save(d)
        self.cli("undo","event","launch")
        self.assertIn("entry: true",self.cli("done","event","Invitations","--note","Already sent"))
        self.assertEqual(self.event()["tasks"]["launch"]["status"],"Done")
        self.cli(*self.launch,status=1)

    def pitch(self):
        self.create("--access","private","--remote","--modules","pitches","--venue","Hall",
                    "--date","2027-03-19","--start","18:00","--end","20:00","--deck","v1",
                    "--capacity","40","--confirmed","35","--held","2","--offers","1")
        self.cli("run-show","event","--pitch-mode","contest","--pitch-count","6","--judges","4")
        d = self.event()
        d["show"]["version"] = "v1"
        for b in d["show"]["blocks"]:
            b.update(crew=dict(host="A",screen="B",door="C",timer="D"),pages=1)
        d["handover"] = dict(version="v1",deck="v1",pages=len(d["show"]["blocks"]),entrance="East",
            lead="A",backup="E",backups=dict(host="E",screen="F",door="G",timer="H"),
            late="Shorten pairs.",offline="Paper cards",rehearsal="Lead checked both laptops")
        self.save(d)
        self.done("brief","room")

    def test_no_skipped_rehearsal(self):
        self.pitch()
        for key in ("lineup","show"):
            with self.subTest(key=key):
                self.cli("skip","event",key,"--note","No time",status=2)
        self.cli("done","event","handoff","--note","Ready",status=2)
        d = self.event()
        for k in ("lineup","show","handoff"):
            d["tasks"][k].update(status="Done" if k=="handoff" else "Not needed",note="Ready")
        self.save(d)
        self.assertFalse(self.payload(*self.final,status=1)["final"])

    def test_rehearsal_changes(self):
        self.pitch()
        self.done("lineup","show","handoff")
        self.assertTrue(self.payload(*self.final)["final"])
        original = self.file.read_text()
        for edit in ("minutes","crew","deck","backup"):
            with self.subTest(edit=edit):
                d = json.loads(original)
                b = d["show"]["blocks"][0]
                if edit == "minutes":
                    b["minutes"] -= 1
                elif edit == "crew":
                    b["crew"]["host"] = "Z"
                elif edit == "backup":
                    d["handover"]["backup"] = "Y"
                else:
                    d["facts"]["deck"] = d["handover"]["deck"] = "v2"
                self.save(d)
                self.assertFalse(self.payload(*self.final,status=1)["final"])
