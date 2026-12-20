import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from tools import build_release as release


class Release(unittest.TestCase):
    def test_public_inventory_and_links(self):
        paths = release.inventory()
        with contextlib.redirect_stdout(io.StringIO()):
            release.verify(paths)
        self.assertEqual(len(paths),len(set(paths)))
        self.assertNotIn(release.SKILL/"templates/private-notes.md",paths)
        self.assertNotIn(release.ROOT/"events/event.json",paths)

    def test_release_contract(self):
        from urllib.parse import parse_qs, urlsplit
        import csv
        import re
        readme = (release.ROOT/"README.md").read_text()
        first = readme.split("| Start with your job")[0]
        self.assertIn("docs/cover.png",first)
        self.assertIn("downloads/event-planner.xlsx",first)
        self.assertIn("### Try a venue change",readme)
        self.assertIn("examples/practice-runs.md",readme)
        contact = re.search(r"https://unicornembassy.com/[^) ]+#event-help",readme)
        self.assertIsNotNone(contact)
        self.assertEqual(parse_qs(urlsplit(contact.group()).query)["utm_source"],["github-kit"])
        with (release.ROOT/"data/event-places.csv").open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        countries = {r["country"] for r in rows} - {"Global"}
        self.assertIn(f"{len(rows)} places to reach an audience",readme)
        self.assertIn(f"in {len(countries)} countries",readme)
        brief = (release.SKILL/"templates/event-brief.md").read_text()
        for field in ("Minimum program","Latest safe switch","Decision owner","Next check"):
            self.assertIn(field,brief)
        with tempfile.TemporaryDirectory() as folder:
            dest=Path(folder)
            with contextlib.redirect_stdout(io.StringIO()):
                release.build(release.inventory(),dest)
            for kind,root in (("kit","founder-meetup-kit/"),("skill","founder-meetup/")):
                archive=dest/f"founder-meetup-{kind}-v{release.VERSION}.zip"
                if kind=="skill":
                    self.assertIn("/download/v"+release.VERSION+"/"+archive.name, readme)
                with ZipFile(archive) as files:
                    if kind == "kit":
                        self.assertIn(root+"examples/practice-runs.md",files.namelist())
                    self.assertEqual(len(files.namelist()),len(set(files.namelist())))
                    for rel in ("LICENSE","CREDITS.md","data/event-places.csv","downloads/event-planner.xlsx"):
                        self.assertEqual(files.read(root+rel),(release.ROOT/rel).read_bytes())

    def test_reject_private_values(self):
        public = "<yan" + "@nerovny.com>"
        with self.assertRaises(ValueError):
            release.scan_text(public, release.SKILL/"SKILL.md")
        with self.assertRaises(ValueError):
            release.scan_text(public + " <guest" + "@example.org>", release.ROOT/"README.md")
        with self.assertRaises(ValueError):
            release.scan_text("By " + "Example" + " Person", "page.md")
        for i,fragment in enumerate([
                "contact: " + "Example" + " Person",
                "sample" + "@" + "example.org",
                "/" + "Users" + "/example/notes",
                "internal" + ": " + str(42),
                "sponsor paid" + " " + chr(36) + str(800),
                "api_key" + "=" + "x"*16,
                "ghp" + "_" + "x"*28,
                "-----BEGIN " + "PRIVATE KEY-----",
                "5"*3]):
            with self.subTest(case=i), self.assertRaises(ValueError):
                release.scan_text(fragment, "fixture")

    def test_binary_changes_and_embedded_content(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/"cover.png"
            p.write_bytes((release.ROOT/"docs/cover.png").read_bytes()+b"changed")
            with self.assertRaises(ValueError):
                release.check_binary(p)
            p=Path(folder)/"event-planner.xlsx"
            with ZipFile(p,"w") as book:
                book.writestr("docProps/core.xml","<author>sample"+"@"+"example.org</author>")
            with self.assertRaisesRegex(ValueError,"private data"):
                release.check_binary(p)

    def test_extra_files_and_links_are_excluded(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder).resolve()
            skill=root/"skill"
            (skill/"data").mkdir(parents=True)
            (skill/"data/notes.md").write_text("private")
            directory=skill/"data/event-places.csv"
            directory.write_text(release.PLACE_HEADER+"\n")
            with patch.object(release,"ROOT",root), patch.object(release,"SKILL",skill):
                self.assertIn(directory,release.inventory())
                self.assertNotIn(skill/"data/notes.md",release.inventory())
                if hasattr(Path,"symlink_to"):
                    link=skill/"link.md"
                    try:
                        link.symlink_to(skill/"data/notes.md")
                    except OSError:
                        self.skipTest("No symlink support")
                    with self.assertRaises(ValueError):
                        release.verify([link])
