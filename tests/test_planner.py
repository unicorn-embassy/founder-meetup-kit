import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/founder-meetup"


class Offline(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cwd = Path(tmp.name)
        self.script = SKILL / "scripts/meetup.py"
        self.file = self.cwd / "event/event.json"

    def payload(self, *args, status=0):
        p = subprocess.run([sys.executable, str(self.script), *args, "--json"],
                           cwd=self.cwd, capture_output=True, text=True)
        self.assertEqual(p.returncode, status, p.stderr + p.stdout)
        result = json.loads(p.stdout)
        self.assertEqual(result["code"], status)
        self.assertNotIn("\x1b", str(result))
        return result

    def cli(self, *args, status=0):
        return "\n".join(self.payload(*args, status=status)["lines"])

    def create(self, *args):
        self.cli("new", "event", "--city", "Lakeport", "--tz", "UTC", *args)

    def save(self, d):
        self.file.write_text(json.dumps(d))

    def test_standalone_install(self):
        for tool in (".claude", ".agents"):
            copy = shutil.copytree(SKILL, self.cwd / tool / "skills/founder-meetup")
            self.script = copy / "scripts/meetup.py"
            self.assertIn("OK:", self.cli("selftest"))
            self.assertIn("confirmation email", self.cli("demo"))
        self.create("--format", "dinner")
        self.assertNotIn("pitch", self.cli("status", "event").lower())
        self.assertNotIn("Blocked", self.cli("today", "event"))
        self.assertIn("Date open", self.cli("next", "event"))

    def test_adopt_and_repeat(self):
        self.file.parent.mkdir()
        note = self.file.parent / "bio.md"
        note.write_text("Already here")
        args = ("event", "--city", "Lakeport", "--tz", "UTC")
        self.cli("new", *args, status=2)
        self.assertIn("bio.md", self.cli("adopt", *args))
        original = self.file.read_bytes()
        self.cli("adopt", *args, status=2)
        self.cli("change", "event", "--date", "2027-01-01", "--dry-run")
        self.assertEqual(self.file.read_bytes(), original)
        self.assertEqual(note.read_text(), "Already here")

    def test_dependencies_and_wait(self):
        self.create("--date","2027-03-12","--venue","Mill","--kickoff","2027-02-01")
        self.cli("done","event","room","--note","premature",status=2)
        self.cli("done","event","brief","--note","file")
        self.cli("wait","event","room","--note","hours","--approval")
        self.assertIn("Waiting for approval",self.cli("status","event"))
        self.cli("unwait","event","room")
        self.cli("later","event","room","--until","2030-01-01","--note","access")
        self.assertNotIn("Venue", self.cli("next","event"))
        self.cli("done","event","room","--note","written")
        self.cli("change","event","--date","2027-03-19")
        result = self.cli("status","event")
        self.assertRegex(result, r"Tue 23 Feb +Venue +Lead +In progress")
        self.assertRegex(result, r"Wed 17 Feb +Event brief +Organizer +Done")
        self.cli("undo","event","brief")
        self.cli("skip","event","mix","--note","private")
        self.assertIn("Not needed",self.cli("status","event"))

    def test_move(self):
        shutil.copytree(ROOT/"examples/lakeport",self.file.parent)
        invite = self.file.parent / "invitation.md"
        invite.write_text(invite.read_text().replace("Deadline: 2027-03-12", "Deadline: 2027-03-19"))
        self.cli("change","event","--date","2027-03-26","--venue","Dock","--partners","")
        result = self.cli("check","event",status=1)
        for error in ("wrong date","wrong venue","wrong map","old partners","Check by hand","PDF"):
            self.assertIn(error,result)
        self.assertNotIn("invitation.md:10 ",result)

    def test_registration(self):
        args = ("--target","80","--current","110","--capacity","100")
        result = self.cli("registrations",*args,"--rates","40,50,60")
        self.assertIn("unknown",result)
        self.assertIn("waitlist",result)
        self.cli("registrations",*args,"--rates","0,50,60",status=2)
        self.cli("registrations",*args,"--rates","40,50,60","--confirmed","101",status=1)

    def test_show(self):
        shutil.copytree(ROOT/"examples/lakeport",self.file.parent)
        self.assertIn("19:15",self.cli("run-show","event"))
        self.assertIn("over by 10",self.cli("delay","event","--minutes","15",status=1))
        data = json.loads(self.file.read_text())
        pitch = data["show"]["blocks"][5]
        pitch.update(pitch=10,judges=5)
        pitch["crew"]["timer"]="A"
        self.save(data)
        out = self.cli("run-show","event",status=1)
        self.assertIn("52 scorecards",out)
        self.assertIn("20:19",out)
        self.assertIn("double booking",out)

    def test_delivery_and_media(self):
        self.create("--date","2027-03-19","--venue","Loft")
        d = json.loads(self.file.read_text())
        msg = dict(file="a.txt",uses=["date"],recipient="A",time="12:00",sender="host",
                   channel="mail",context="No prior offer",promises_seat=False,decision="pending",attachments=["one.pdf"])
        d["materials"]={"draft":msg, "film":dict(file="one.pdf",includes=["A","B"],uses=[])}
        d["permissions"]={"A":{"film":"yes"},"B":{"film":"no"}}
        file = self.file.parent/"one.pdf"
        file.write_bytes(b"draft")
        (self.file.parent/"a.txt").write_text("Offer for A")
        self.save(d)
        cmd = ("review-message","event","draft","--recipient")
        self.assertIn("no decision",self.cli(*cmd,"A",status=1))
        import hashlib
        d["manual_checks"]={"one.pdf":dict(date="2027-03-01", by="tech", proof="Reviewed",
            version=hashlib.sha256(file.read_bytes()).hexdigest())}
        msg["decision"]="yes"
        self.save(d)
        msg["approved"]=self.payload(*cmd,"A",status=1)["version"]
        self.save(d)
        self.assertIn("no release for B",self.cli(*cmd,"A",status=1))
        self.assertIn("no release for B",self.cli("check","event",status=1))
        for who in ("A","B"):
            d["permissions"][who]["film"]=dict(decision="yes",version=d["manual_checks"]["one.pdf"]["version"])
        self.save(d)
        msg["approved"]=self.payload(*cmd,"A",status=1)["version"]
        self.save(d)
        self.assertIn("OK:",self.cli(*cmd,"A"))
        self.assertIn("wrong recipient",self.cli(*cmd,"B",status=1))
        file.write_bytes(b"changed")
        self.assertIn("expired",self.cli(*cmd,"A",status=1))
        d["manual_checks"]["one.pdf"]["version"]=hashlib.sha256(file.read_bytes()).hexdigest()
        self.save(d)
        msg["approved"]=self.payload(*cmd,"A",status=1)["version"]
        self.save(d)
        self.assertIn("no release",self.cli(*cmd,"A",status=1))
        del d["materials"]["film"]
        self.save(d)
        self.assertIn("register",self.cli(*cmd,"A",status=1))

    def test_closure(self):
        shutil.copytree(ROOT/"examples/lakeport",self.file.parent)
        self.assertIn("OK:",self.cli("close","event"))
        d=json.loads(self.file.read_text())
        d["registration_open"]=True
        d["promises"][0]["delivered"]=False
        self.save(d)
        result=self.cli("close","event",status=1)
        self.assertIn("outstanding",result)
        self.assertIn("registration",result)

    def test_demo_plain_and_useful(self):
        result = subprocess.run([sys.executable, str(self.script), "demo"], cwd=self.cwd,
                                check=True, text=True, capture_output=True).stdout
        self.assertTrue(20 <= len(result.splitlines()) <= 30)
        self.assertEqual(list(self.cwd.iterdir()), [])
        for phrase in ("one week", "invite.md:2", "reminder.txt:1", "Draft for guests", "OK:"):
            self.assertIn(phrase, result)
        self.assertIn(" new ", result.splitlines()[-1])
        self.assertNotRegex(result, r"\x1b|BLOCKED|Recheck:|✓|☐")

    def test_today_separates_replies_from_dependencies(self):
        self.create("--date","2020-01-03","--modules","talks")
        self.cli("done","event","Event brief","--note","Agree on a first customer question")
        self.cli("wait","event","Venue","--note","Loft: confirm the entrance","--approval")
        result = self.payload("today","event")
        actions, waiting = "\n".join(result["lines"]).split("Waiting for a reply")
        self.assertIn("Speakers (Host)", actions)
        self.assertNotIn("Event page", actions)
        self.assertIn("Loft: confirm the entrance", waiting)
        self.assertIn("needs approval", waiting)
        self.assertTrue(any(t["waiting"] and t["id"] == "room" for t in result["tasks"]))
        self.assertNotRegex(actions, "2020-01|mix|Blocked by|\\|")
        self.cli("later","event","Speakers","--until","2099-01-01","--note","After the call")
        self.cli("done","event","Follow-up plan","--note","Draft ready")
        self.assertIn("Nothing due today", self.cli("today","event"))

    def test_move_loose_files_and_map(self):
        self.create("--date","2027-03-19","--venue","Mill","--map","https://example.org/mill")
        drafts = self.file.parent/"drafts"
        drafts.mkdir()
        note = drafts/"notice.md"
        note.write_text("Meet us\nAt Mill\nMap: https://example.org/mill\n")
        outside = self.cwd/"private.txt"
        outside.write_text("Mill")
        (drafts/"link.txt").symlink_to(outside)
        self.cli("done","event","Event brief","--note","Meet a buyer")
        self.cli("wait","event","Venue","--note","Mill: check the old entrance")
        cmd = ("change","event","--venue","Mill Hall")
        raw = self.file.read_bytes()
        preview = self.payload(*cmd,"--dry-run")
        self.assertEqual(self.file.read_bytes(),raw)
        changed = self.payload(*cmd)["changes"]
        self.assertEqual(preview["changes"],changed)
        self.assertNotIn("old entrance",self.cli("today","event"))
        self.assertEqual(changed["reopened"],["room"])
        self.assertIn("old entrance",json.loads(self.file.read_text())["history"][-1]["previous_tasks"]["room"]["note"])
        self.assertEqual([h["line"] for h in changed["matches"]],[2,3])
        self.assertIn("drafts/notice.md:2", "\n".join(preview["lines"]))
        self.assertIn("guests", changed["notify"])
        self.assertTrue(changed["platform"])
        self.assertIn("Mill Hall",changed["draft"])
        self.assertNotIn("example.org/mill",changed["draft"])
        self.assertIn("drafts/link.txt",changed["skipped"])
        self.assertIn("old venue",self.cli("check","event"))
        note.write_text("At Mill Hall")
        self.assertNotIn("old venue",self.cli("check","event"))

    def test_first_evening_and_handover(self):
        self.create("--venue","Mill","--date","2027-03-19")
        self.cli("change","event","--venue","Loft")
        self.assertIn("--start",self.cli("pack","event","--role","host",status=2))
        cmd = ("run-show","event","--start","18:00","--end","20:00")
        self.cli(*cmd,"--dry-run")
        self.assertIsNone(json.loads(self.file.read_text())["show"])
        plan = self.payload(*cmd)
        self.assertEqual(plan["blocks"][-1]["end"],"19:50")
        self.cli(*cmd,status=2)
        host = self.cli("pack","event","--role","host")
        self.assertIn("19:40",host)
        self.assertIn("Loft",host)
        self.assertNotIn("[event]",host)
        self.assertIn("Guest follow-up",self.cli("after","event"))
        self.assertIn("registration",self.cli("close","event",status=1))

    def test_bad_input_gives_a_next_step(self):
        self.assertIn("--tz",self.cli("new","event","--city","Oslo",status=2))
        self.assertIn("YYYY-MM-DD",self.cli("new","event","--city","Oslo","--tz","UTC",
                                          "--date","2027-02-30",status=2))
        self.assertFalse(self.file.exists())
        self.create()
        self.assertIn("status",self.cli("done","event","unknown","--note","test",status=2))
        self.assertIn("Europe/Lisbon",self.cli("new","other","--city","Oslo","--tz","Bad/Zone",status=2))
        self.file.write_text("{")
        self.assertIn("line 1",self.cli("today","event",status=2))

    @unittest.skipIf(sys.platform == "win32", "Needs a Unix terminal")
    def test_terminal_marks_and_no_color(self):
        import os
        import pty
        env = dict(os.environ, TERM="xterm-256color", PYTHONIOENCODING="utf-8")
        env.pop("NO_COLOR", None)
        for color in (True, False):
            if not color:
                env["NO_COLOR"] = "1"
            master, slave = pty.openpty()
            try:
                subprocess.run([sys.executable, str(self.script), "demo"], stdout=slave,
                               cwd=self.cwd, env=env, check=True, timeout=10)
                os.set_blocking(master, False)
                text = os.read(master, 8192).decode()
                self.assertIn("✓", text)
                self.assertIn("☐", text)
                self.assertEqual("\x1b[" in text, color)
            finally:
                os.close(slave)
                os.close(master)
