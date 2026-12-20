import csv
import json
import shutil
import subprocess
import unittest
from pathlib import Path

import test_planner as base

ROOT, SKILL = base.ROOT, base.SKILL


class Workflows(unittest.TestCase):
    setUp = base.Offline.setUp
    cli = base.Offline.cli
    payload = base.Offline.payload
    create = base.Offline.create
    save = base.Offline.save

    def ready(self):
        self.create("--venue","Hall","--date","2027-03-19","--start","18:00","--end","20:00",
                    "--kickoff","2027-01-01","--modules","talks,recording")
        d = json.loads(self.file.read_text())
        for key in ("brief","room","campaign","page","speakers","launch","media"):
            d["tasks"][key].update(status="Done",note="Checked in writing")
        d["seats"]=dict(capacity=40,confirmed=40,held=0,offers=0,checked_at="2027-01-01T10:00+00:00")
        d["materials"]["tickets"]=dict(external=True,entry=True,uses=["date","venue"],
            verified=dict(by="Host",date="2027-01-01",url="https://example.org/night",proof="Tested"))
        self.save(d)
        return d

    def test_undo_and_required(self):
        d=self.ready()
        cmd=("check","event","--launch")
        self.assertTrue(self.payload(*cmd)["can_launch"])
        self.cli("undo","event","room")
        self.assertFalse(self.payload(*cmd,status=1)["can_launch"])
        for key in ("page","launch"):
            self.assertNotEqual(json.loads(self.file.read_text())["tasks"][key]["status"],"Done")
        for key in ("brief","room","page","campaign"):
            with self.subTest(key=key):
                self.save(d)
                self.cli("undo","event",key)
                self.cli("skip","event",key,"--note","No time",status=2)
                invalid=json.loads(json.dumps(d))
                invalid["tasks"][key]["status"]="Not needed"
                self.save(invalid)
                self.assertFalse(self.payload(*cmd,status=1)["can_launch"])

    def test_shrinking_room(self):
        d=self.ready()
        d["seats"]["capacity"]=32
        self.save(d)
        self.assertIn("short by 8",self.cli("check","event","--launch",status=1))
        self.cli("run-show","event")
        self.assertIn("short by 8",self.cli("pack","event","--role","lead",status=1))
        self.cli("change","event","--venue","Dock")
        seats=json.loads(self.file.read_text())["seats"]
        self.assertFalse(seats.get("checked_at"))
        self.assertEqual(seats["confirmed"],40)
        self.cli("change","event","--capacity","32","--confirmed","40","--held","0","--offers","0")
        self.assertIn("short by 8",self.cli("today","event"))

    def test_calendar_and_mail(self):
        d=self.ready()
        for filename in ("old.ics","message.eml"):
            with self.subTest(file=filename):
                (self.file.parent/filename).write_text("DTSTART;TZID=Europe/Oslo:20261230T180000")
                d["history"]=[dict(old=dict(date="2026-12-30"))]
                d["manual_checks"]=dict(platform=dict(by="Lead",date="2027-01-01",proof="Checked"))
                (self.file.parent/"draft.txt").write_text("See you at Hall")
                msg=dict(file="draft.txt",uses=[],recipient="A",time="12:00",sender="host",
                         channel="mail",context="Update",decision="yes",promises_seat=False,attachments=[filename])
                d["materials"].update(mail=msg,invite=dict(file=filename,uses=[],includes=[]))
                self.save(d)
                cmd=("review-message","event","mail","--recipient","A")
                msg["approved"]=self.payload(*cmd,status=1)["version"]
                self.save(d)
                self.assertIn(filename,self.cli(*cmd,status=1))
                self.assertIn(filename,self.cli("check","event","--launch",status=1))
                import hashlib
                file = self.file.parent/filename
                file.write_text("Reviewed update")
                d["manual_checks"][filename] = dict(by="Lead",date="2027-01-02",proof="Checked after move",
                    version=hashlib.sha256(file.read_bytes()).hexdigest())
                self.save(d)
                msg["approved"]=self.payload(*cmd,status=1)["version"]
                self.save(d)
                self.assertTrue(self.payload("check","event","--launch")["can_launch"])
                self.assertIn("OK:",self.cli(*cmd))
                file.write_text("Unreviewed change")
                self.assertIn("manual_checks",self.cli(*cmd,status=1))
                file.unlink()

    def test_move_queue(self):
        self.ready()
        self.cli("change","event","--venue","Dock","--date","2099-03-20")
        out=self.cli("today","event")
        for name in ("Venue","Recording","Speakers","Event page"):
            self.assertIn(name,out)
        self.cli("done","event","room","--note","New limit")
        self.assertNotIn("Venue (Lead)",self.cli("today","event"))

    def test_promise_log(self):
        shutil.copytree(ROOT/"examples/lakeport",self.file.parent)
        log=self.file.parent/"promises.csv"
        log.write_text("partner_id,promise_id,promise,owner,due_date,status,live_link_or_file,delivered_to_partner_on\n"
                       "P,C3,Photos,Camera,2027-03-22,waiting,,\n")
        self.assertFalse(self.payload("close","event","--strict",status=1)["can_close"])
        out=self.cli("after","event")
        for term in ("C3","Photos","Camera","2027-03-22","proof"):
            self.assertIn(term,out)
        self.assertNotIn("All tasks",out)
        log.write_text(log.read_text().replace("waiting,,","delivered,album,2027-03-22"))
        self.assertTrue(self.payload("close","event","--strict")["can_close"])
        log.write_text(log.read_text()+log.read_text().splitlines(True)[1])
        self.assertIn("unique ID",self.cli("close","event","--strict",status=2))

    def test_handoff(self):
        self.create("--access","private","--remote","--modules","pitches","--venue","Hall",
                    "--date","2027-03-19","--start","18:00","--end","20:00")
        self.cli("run-show","event")
        with self.subTest(early=True):
            self.cli("done","event","handoff","--note","Ready",status=2)
        cmd=("pack","event","--role","lead")
        self.assertIn("Draft",self.cli(*cmd))
        out=self.cli(*cmd,"--final",status=1)
        for key in ("crew","pages","entrance","backup","offline"):
            self.assertIn(key,out)

    def test_final_offline_round(self):
        self.create("--access","private","--remote","--modules","pitches","--venue","Hall",
                    "--date","2027-03-19","--start","18:00","--end","20:00","--deck","slides-v2",
                    "--capacity","40","--confirmed","35","--held","2","--offers","1")
        self.cli("run-show","event","--pitch-mode","contest","--pitch-count","6","--judges","4")
        d=json.loads(self.file.read_text())
        show=d["show"]
        show["version"]="v2"
        for b in show["blocks"]:
            b.update(crew=dict(host="A",screen="B",door="C",timer="D"),pages=6 if "pitch" in b else 1)
        pages=sum(b["pages"] for b in show["blocks"])
        d["handover"]=dict(version="v2",deck="slides-v2",pages=pages,entrance="East",
            lead="A",backup="E",backups=dict(host="E",screen="F",door="G",timer="H"),
            late="A may cut 10 min from pairs. Protect slots and pack-up.",
            offline="Use paper cards and spare laptop.",rehearsal="E checked both copies with A")
        self.save(d)
        for k in ("brief","room","lineup","show","handoff"):
            self.cli("done","event",k,"--note","Lead accepted at rehearsal")
        cmd=("pack","event","--role","lead","--final")
        out=self.cli(*cmd)
        for value in ("Final","East","40","v2","slides-v2","Backup: E","paper","cut 10","conflicts"):
            self.assertIn(value,out)
        self.assertEqual(self.payload("delay","event","--minutes","15",status=1)["spare"],-10)
        d=json.loads(self.file.read_text())
        next(b for b in d["show"]["blocks"] if b["name"]=="Meet in pairs")["minutes"]-=10
        d["show"]["version"]="v3"
        self.save(d)
        self.assertIn("version",self.cli(*cmd,status=1))
        d["handover"]["version"]="v3"
        self.save(d)
        self.assertEqual(self.payload("delay","event","--minutes","15")["spare"],0)
        self.assertFalse(self.payload(*cmd,status=1)["final"])
        self.cli("undo","event","show")
        revised = json.loads(self.file.read_text())
        revised["handover"] = d["handover"]
        self.save(revised)
        for k in ("show","handoff"):
            self.cli("done","event",k,"--note","Repeated rehearsal for v3")
        self.assertTrue(self.payload(*cmd)["final"])

    def test_move_unresolved(self):
        self.ready()
        (self.file.parent/"notice.ics").write_text("DTSTART;TZID=Europe/Oslo:20270319T180000")
        self.cli("change","event","--date","2099-03-20","--venue","Dock","--start","18:30",
                 "--capacity","32","--confirmed","40","--held","0","--offers","0")
        self.cli("wait","event","speakers","--note","Awaiting new slot")
        out=self.cli("today","event")
        for value in ("notice.ics","Recording","Awaiting new slot","short by 8"):
            self.assertIn(value,out)
        launch=self.payload("check","event","--launch",status=1)
        self.assertFalse(launch["can_launch"])
        self.assertEqual(launch["seats"]["deficit"],8)
        self.assertIn("finish speakers"," ".join(launch["issues"]))

    def test_missing_json_delivery(self):
        shutil.copytree(ROOT/"examples/lakeport",self.file.parent)
        d=json.loads(self.file.read_text())
        d["promises"].append(dict(item="Photos",owner="Camera",due_date="2027-03-22",delivered=False))
        self.save(d)
        self.assertIn("Photos",self.cli("after","event"))
        self.cli("close","event","--strict",status=1)

    def test_contest(self):
        self.create("--modules","pitches","--start","18:00","--end","20:00")
        cmd=("run-show","event","--pitch-count","6","--judges","3")
        out=self.payload(*cmd,"--dry-run")
        self.assertEqual(next(b["minutes"] for b in out["blocks"] if "minutes" in b),54)
        out=self.payload(*cmd,"--pitch-mode","contest")
        for text in ("24 scorecards","recusal","Rules","Count","alternate"):
            self.assertIn(text," ".join(out["lines"]))
        self.assertEqual(self.payload("delay","event","--minutes","15",status=1)["spare"],-10)

    def test_ten_days_and_six_pitches(self):
        self.create("--date","2027-03-19","--kickoff","2027-03-09","--modules","talks,pitches",
                    "--start","18:00","--end","20:00")
        rows = {r["id"]:r for r in self.payload("status","event")["tasks"]}
        self.assertEqual(rows["brief"]["due"], "2027-03-09")
        self.assertLess(rows["campaign"]["due"],rows["launch"]["due"])
        self.assertIn("campaign",rows["launch"]["blocked_by"])
        self.assertEqual(rows["show"]["due"],"2027-03-18")
        out = self.payload("run-show","event","--pitch-count","6","--pitch-mode","showcase")
        self.assertNotIn("scorecards"," ".join(out["lines"]))
        self.assertEqual(out["blocks"][3]["minutes"],48)
        self.assertEqual(out["blocks"][3]["end"],"19:33")
        self.assertEqual(self.payload("delay","event","--minutes","15",status=1)["spare"],-15)
        d = json.loads(self.file.read_text())
        block = d["show"]["blocks"][3]
        block.update(pitch=10)
        self.save(d)
        self.assertEqual(self.payload("run-show","event",status=1)["blocks"][3]["minutes"],80)
        block.update(pitch=1,handover=0)
        self.save(d)
        self.assertEqual(self.payload("run-show","event")["blocks"][3]["minutes"],7)

    def test_new_capacity_starts_empty(self):
        self.create("--capacity","40")
        today = self.payload("today","event")
        self.assertEqual(today["rechecks"],[])
        self.assertEqual(today["seats"]["available"],40)
        self.cli("change","event","--capacity","32")
        self.assertIn("Recheck",self.cli("today","event"))

    def test_open_registration(self):
        args = ("registrations","--capacity","40","--venue-limit","55","--seating","standing",
                "--current","90","--target","40","--confirmed","80")
        r = self.payload(*args)
        self.assertEqual((r["expected"],r["cautious"],r["available"],r["waitlisted"]),(40,52,4,10))
        self.assertEqual(r["scenarios"][1]["needed"],80)
        self.assertTrue(r["scenarios"][1]["fits"])
        self.assertEqual(self.payload(*args,"--offers","4")["available"],0)
        self.assertEqual(self.payload(*args,"--held","3")["available"],0)
        for extra in (("--offers","5"),("--held","4"),("--cautious-rate","70")):
            self.assertEqual(self.payload(*args,*extra,status=1)["deficit"],1)
        for rate in ("0","49","101"):
            self.cli(*args,"--cautious-rate",rate,status=2)

    def test_dinner_target_is_not_a_booking_instruction(self):
        result = self.cli("registrations","--format","dinner","--target","40","--capacity","40",
                          "--current","80","--confirmed","40")
        self.assertNotIn("80 registrations",result)
        self.assertIn("two days",result)

    def test_saved_high_rate_and_door_notes(self):
        self.ready()
        self.cli("change","event","--venue-limit","55","--seating","standing","--capacity","40",
                 "--confirmed","80","--held","0","--offers","0")
        self.cli("change","event","--cautious-rate","70")
        self.assertEqual(self.payload("check","event","--launch",status=1)["seats"]["cautious"],56)
        self.cli("change","event","--cautious-rate","65")
        self.cli("run-show","event")
        lead = self.cli("pack","event","--role","lead")
        self.assertIn("Stop entry at 55",lead)
        self.assertIn("12 may stand",lead)

    def test_paid_scenarios_follow_room_check(self):
        args = ("registrations","--capacity","40","--venue-limit","55","--target","40",
                "--current","40","--confirmed","40","--ticket","paid","--seating","standing")
        r = self.payload(*args)
        self.assertEqual([s["expected"] for s in r["scenarios"]],[31,32,40])
        self.cli("new","event","--city","Lakeport","--tz","UTC","--ticket","paid",
                 "--cautious-rate","65",status=2)
        self.assertFalse(self.file.exists())

    def test_prepaid_and_seated(self):
        args = ("registrations","--capacity","40","--venue-limit","55","--target","40",
                "--current","80","--confirmed","40")
        paid = self.payload(*args,"--ticket","paid","--seating","standing")
        self.assertEqual((paid["expected"],paid["cautious"],paid["available"]),(32,40,15))
        for fmt in ("dinner","workshop"):
            r = self.payload(*args,"--format",fmt,"--seating","standing")
            self.assertEqual((r["available"],r["waitlisted"]),(0,40))
            self.assertIn("Waitlist"," ".join(r["lines"]))
            self.cli(*args,"--format",fmt,"--offers","1",status=1)
        self.cli(*args,"--venue-limit","39",status=1)
        self.cli(*args,"--venue-limit","0",status=2)

    def test_open_launch_and_move(self):
        self.ready()
        counts = ("--capacity","40","--confirmed","80","--held","0","--offers","0")
        self.cli("change","event",*counts,"--seating","standing","--venue-limit","55")
        launch = ("check","event","--launch")
        self.assertTrue(self.payload(*launch)["can_launch"])
        self.assertIn("Waitlist",self.cli("change","event",*counts,"--venue-limit","52"))
        self.assertEqual(self.payload(*launch)["seats"]["available"],0)
        self.cli("change","event",*counts,"--venue-limit","51")
        self.assertEqual(self.payload(*launch,status=1)["seats"]["deficit"],1)
        self.cli("change","event","--venue","Dock")
        s = json.loads(self.file.read_text())["seats"]
        self.assertNotIn("venue_limit",s)
        self.assertEqual(s["confirmed"],80)
        self.assertIn("Recheck",self.cli("today","event"))
        self.assertIn("short by 40",self.cli("change","event",*counts))
        self.assertIn("4 more",self.cli("change","event",*counts,"--venue-limit","55","--seating","standing"))

    def test_direct_costs_only(self):
        p = self.cwd/"price.json"
        p.write_text(json.dumps(dict(bills=[[500,100],[80,0]],cash=480,riskLimit=0,
                                     days=[["2027-02-01",480,0]])))
        result = self.payload("floor",str(p))
        self.assertEqual((result["floor"],result["ask"]),(480,480))

    def test_seat_pool(self):
        args = ("registrations","--capacity","40","--current","67","--target","40","--rates","40,50,60")
        self.assertIsNone(self.payload(*args)["scenarios"][-1]["expected"])
        out = self.payload(*args,"--confirmed","40","--replacements","3")
        r = out["scenarios"][-1]
        self.assertEqual((out["waitlisted"],out["available"],r["needed"],r["expected"],r["fits"]),(27,0,67,24,False))
        self.assertEqual(out["replacement_scenario"]["confirmed"],40)
        self.assertEqual(self.payload(*args,"--confirmed","0")["scenarios"][0]["expected"],0)
        self.cli(*args,"--confirmed","37","--held","2","--offers","2",status=1)
        self.cli(*args,"--confirmed","40","--waitlisted","28",status=2)

    def test_scope(self):
        for route in ("speaker","external","cohost","own","remote"):
            self.cli("new",route,"--city","Lakeport","--tz","UTC","--route",route,
                     "--format","dinner","--modules","partners")
            ids = {t["id"] for t in self.payload("status",route)["tasks"]}
            self.assertFalse(ids & {"page","mix","close-page"})
            self.assertEqual("room" in ids,route not in ("external","speaker"))
            self.assertIn({"speaker":"slot","external":"exchange","cohost":"split",
                           "own":"room","remote":"handoff"}[route],ids)

    def test_conference(self):
        self.create("--route","conference","--remote","--date","2027-04-20","--kickoff","2026-12-20")
        r = {t["id"]:t for t in self.payload("status","event")["tasks"]}
        self.assertEqual(r["brief"]["due"],"2026-12-20")
        self.assertIn("risk",r["room"]["blocked_by"])
        self.assertIn("handoff",r["day"]["blocked_by"])
        self.assertLess(r["launch"]["due"], "2027-03-01")
        f = ROOT/"examples/tracks.csv"
        cmd = ("tracks",str(f),"--capacity","600")
        self.assertEqual(self.payload(*cmd)["peak"],600)
        self.assertIn("transfer",self.cli(*cmd,"--transfer","16",status=1))
        bad = self.cwd/"bad.csv"
        bad.write_text(f.read_text().replace("360,360","300,360"))
        self.assertIn("room capacity",self.cli("tracks",str(bad),"--capacity","600",status=1))

    def test_close_and_manual_verification(self):
        self.create("--venue","Hall","--date","2027-03-19")
        d = json.loads(self.file.read_text())
        d["registration_open"] = False
        self.save(d)
        self.assertFalse(self.payload("close","event")["can_close"])
        self.assertFalse(self.payload("close","event","--strict",status=1)["can_close"])
        self.assertTrue(self.payload("close",str(ROOT/"examples/lakeport"),"--strict")["can_close"])
        d["materials"] = {"poster":{"external":True,"verified":"yes","uses":[]}}
        self.save(d)
        self.assertIn("proof",self.cli("check","event"))

    def test_launch_requires_a_guest_path(self):
        self.create("--venue","Hall","--capacity","40","--confirmed","0","--held","0","--offers","0","--date","2027-03-19","--start","18:00","--end","20:00")
        for key in ("brief","room","campaign","page"):
            self.cli("done","event",key,"--note","Practice confirmation")
        cmd = ("check","event","--launch")
        self.assertFalse(self.payload(*cmd,status=1)["can_launch"])
        d=json.loads(self.file.read_text())
        d["materials"]["tickets"]=dict(external=True,entry=True,uses=["date","start","end","venue"],
            verified=dict(by="Host",date="2027-03-12",url="https://example.org/night",
                          proof="Test confirmation and calendar match"))
        self.save(d)
        self.assertTrue(self.payload(*cmd)["can_launch"])
        self.cli("change","event","--end","20:30")
        self.assertFalse(self.payload(*cmd,status=1)["can_launch"])

    def test_missing_dependencies_and_clock(self):
        shutil.copytree(ROOT/"examples/lakeport",self.file.parent)
        p = self.file.parent/"cover.png"
        p.write_bytes(b"sample")
        d = json.loads(self.file.read_text())
        d["materials"]["invite"]["uses"] = ["date"]
        self.save(d)
        self.assertIn("add venue to uses",self.cli("check","event",status=1))
        self.cli("change","event","--start","21:00",status=2)
        changes = self.payload("change","event","--deck","v2","--start","18:10")["changes"]
        self.assertIn("lineup",changes["reopened"])
        self.assertIn("invite",changes["materials"])
        self.assertIn("cover.png",changes["skipped"])
        self.assertIn("manual_checks",self.cli("check","event",status=1))
        self.assertIn("Align", self.cli("pack","event","--role","host",status=1))

    def test_money_and_receipt_order(self):
        p = self.cwd/"price.json"
        d = dict(bills=[[500,100]],work=80,reserve=20,blocked=30,margin=40,cash=50,riskLimit=100,
                 days=[["2027-02-01",0,800],["2027-02-01",300,0]])
        p.write_text(json.dumps(d))
        r = self.payload("floor",str(p),status=1)
        self.assertEqual((r["floor"],r["ask"],r["gap"]),(530,570,250))
        d["bills"]=[[100,105]]
        p.write_text(json.dumps(d))
        self.cli("floor",str(p),status=2)

    def test_directory_and_progress(self):
        f = self.cwd/"places.csv"
        out = self.payload("places","--city","Bangkok")
        scopes = {r["scope"] for r in out["places"]}
        self.assertEqual(scopes,{"Local","National","Global"})
        for row in out["places"]:
            self.assertIn(row["country"],("Thailand","Global"))
            self.assertIn(row["city"],("Bangkok","All"))
            self.assertEqual(row["language"],"unknown")
        self.assertIn("suggested days", " ".join(out["lines"]))
        self.assertFalse(self.payload("places","--language","English")["places"])
        self.assertIn("id,level",self.cli("places","--file",str(f),status=2))
        all_rows = self.payload("places")["places"]
        with (ROOT/"data/event-places.csv").open(encoding="utf-8-sig") as source:
            self.assertEqual(len(all_rows),len(list(csv.DictReader(source))))
        self.assertEqual(len(all_rows),len({row["id"] for row in all_rows}))
        f.write_text("channel,audience,owner,status,source,asked_on,proof,registrations,check_on\n"
                     "Board,makers,lead,asked,board,2027-03-01,,,2027-03-02\n"
                     "Press,makers,host,registrations,press,2027-03-01,page,0,2027-03-03\n")
        self.assertEqual(self.payload("distribution",str(f))["counts"],{"asked":1,"registrations":1})
        f.write_text(f.read_text().replace("page,0",",0"))
        self.cli("distribution",str(f),status=2)

    @unittest.skipUnless(shutil.which("node"),"Node for the offline judging desk")
    def test_adjustment_and_missing_cards(self):
        page = (SKILL/"templates/pitch-desk.html").read_text()
        calc = page.split("<script>")[1].split("const el=")[0]
        subprocess.run(["node","-e",calc+"""
const assert=require('node:assert/strict');
const rows=[['22222','33333','33333','44444'],['33333','44444','44444','55555'],
            ['11111','22222','22222','33333'],['X','44444','44444','55555']];
const r=calc(rows);
assert.deepEqual(r.shift,[1,0,0,-1]);
assert.equal(r.result[3].adj,4);
assert.equal(r.result[3].raw,13/3);
assert.deepEqual(r.result.filter(t=>t.lead).map(t=>t.id),[2,4]);
assert.ok(calc(rows.slice(1)).reason);
rows[3][0]='';
assert.ok(calc(rows).reason);
rows[3][0]='11111';
assert.deepEqual(calc(rows).result[3].flags,[0,1,2,3,4]);
"""],check=True)
