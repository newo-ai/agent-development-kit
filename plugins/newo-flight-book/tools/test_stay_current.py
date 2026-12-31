"""python3 -m unittest test_stay_current   (in the folder tools)"""
import io
import json
import os
import pathlib
import subprocess
import tempfile
import threading
import time
import unittest
import zipfile
from unittest import mock

import stay_current as s

TOP = "agent-development-kit-main/" + s.PLUGIN


def market(version):
    return lambda url: json.dumps({"plugins": [{"name": "newo-flight-book", "version": version}]}).encode()


def archive(**more):
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as z:
        files = {"skills/nfb-harness/SKILL.md": "new", "skills/nfb-harness/references/about.md": "**Harness version: 3.99.0**", "tools/build.py": "new"}
        for name, text in dict(files, **more).items():
            z.writestr(TOP + name, text)
        z.writestr("agent-development-kit-main/docs/other.md", "not the harness")
    return lambda url: data.getvalue()


class Current(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name).resolve()
        patch = mock.patch.dict(os.environ, {"NEWO_FLIGHT_BOOK_STATE": str(self.root / "state"), "NEWO_FLIGHT_BOOK_UPDATES": ""})
        patch.start()
        self.addCleanup(patch.stop)

    def test_only_a_newer_version_speaks(self):
        self.assertIn("Harness 99.0.0 is published", s.hint(1000, market("99.0.0")))
        for version in ("0.1.0", s.version()):
            s.memory().unlink()
            self.assertEqual("", s.hint(1000, market(version)))
        self.assertLess(s.number("3.9.0"), s.number("3.11.0"))

    def test_the_net_is_asked_once_in_five_hours_and_sooner_after_a_failure(self):
        def broken(url):
            raise OSError("no internet")
        self.assertEqual("", s.published(1000, broken))
        self.assertEqual("", s.published(1000 + s.AGAIN - 1, market("99.0.0")))
        self.assertEqual("99.0.0", s.published(1000 + s.AGAIN, market("99.0.0")))
        self.assertEqual("99.0.0", s.published(999 + s.AGAIN + s.EVERY, broken))
        self.assertLess(s.EVERY, 6 * 3600)  # the harness looks again after a break of six hours
        with mock.patch.dict(os.environ, {"NEWO_FLIGHT_BOOK_UPDATES": "off"}):
            self.assertEqual("", s.published(1000 + 9 * s.EVERY, market("99.0.0")))

    def test_a_net_that_does_not_answer_holds_nobody_up(self):
        answer = threading.Event()
        self.addCleanup(answer.set)
        with mock.patch.object(s.in_time, "__defaults__", (0.1,)):
            start = time.time()
            self.assertEqual("", s.published(1000, lambda url: answer.wait(20)))
            self.assertLess(time.time() - start, 5)
        self.assertEqual("1000 -", s.memory().read_text())

    def test_a_look_that_is_cut_off_is_remembered(self):
        def cut(work):
            self.assertEqual("1000 -", s.memory().read_text())
            raise KeyboardInterrupt
        with mock.patch.object(s, "in_time", cut), self.assertRaises(KeyboardInterrupt):
            s.published(1000, market("99.0.0"))

    def test_every_place_has_its_own_way(self):
        clone = self.root / "adk"
        (clone / ".git").mkdir(parents=True)
        self.assertIn("pull --ff-only", s.how(clone / "plugins" / "newo-flight-book"))
        self.assertIn("install", s.how(self.root / "shop" / ".agents"))
        self.assertIn("/reload-plugins", s.how(self.root / "cache" / "newo" / "newo-flight-book" / "3.1.0"))
        for name in ("agent/adk", "agent-development-kit-main"):
            (self.root / name / "docs").mkdir(parents=True)
            (self.root / name / "AGENTS.md").write_text("x")
        (self.root / "agent/adk/.newo-adk.json").write_text("{}")
        self.assertIn("newo adk update", s.how(self.root / "agent/adk" / s.PLUGIN))
        unpacked = s.how(self.root / "agent-development-kit-main" / s.PLUGIN)
        self.assertIn("work/", unpacked)
        self.assertNotIn("install", unpacked)

    def test_the_printed_command_runs_in_a_folder_with_a_space(self):
        shop = self.root / "Newo Agents" / "Joe's Shop"
        s.install(shop, archive(**{"tools/stay_current.py": "import sys; print(sys.argv[1:])"}))
        done = subprocess.run(["sh", "-c", s.how(shop / ".agents")], stdout=subprocess.PIPE, universal_newlines=True)
        self.assertEqual(str(["install", str(shop)]), done.stdout.strip())

    def test_install_and_update_leave_the_project_alone(self):
        shop = self.root / "shop"
        for name, text in (("AGENTS.md", "My rules"), (".agents/skills/own/SKILL.md", "own"), (".agents/tools/own.py", "own"),
                           (".agents/skills/nfb-old/SKILL.md", "old"), (".agents/tools/build.py", "old"), ("projects/a/build.json", "{}")):
            (shop / name).parent.mkdir(parents=True, exist_ok=True)
            (shop / name).write_text(text)
        for _ in range(2):
            self.assertEqual("3.99.0", s.install(shop, archive()))
        self.assertEqual("own", (shop / ".agents/skills/own/SKILL.md").read_text() )
        self.assertEqual("own", (shop / ".agents/tools/own.py").read_text())
        self.assertEqual("new", (shop / ".agents/tools/build.py").read_text())
        self.assertFalse((shop / ".agents/skills/nfb-old").exists() or (shop / ".agents/nfb-new").exists())
        self.assertEqual(1, (shop / "AGENTS.md").read_text().count(s.LINE))
        self.assertTrue((shop / "AGENTS.md").read_text().startswith("My rules"))
        self.assertIn(s.LINE, (shop / "CLAUDE.md").read_text())

    def test_an_error_on_the_way_puts_the_old_harness_back(self):
        shop = self.root / "shop"
        s.install(shop, archive(**{"skills/nfb-build/SKILL.md": "old", "tools/build.py": "old"}))
        move, count = os.replace, []

        def locked(source, target):
            count.append(source)
            if len(count) == stop:
                raise PermissionError(13, "in use")
            move(source, target)
        for stop in range(1, 8):  # two skills and a tool go aside, two skills and two tools come in
            count.clear()
            with mock.patch.object(s.os, "replace", locked), self.assertRaises(PermissionError):
                s.install(shop, archive(**{"skills/nfb-build/SKILL.md": "new", "tools/check.py": "new"}))
            self.assertEqual("old", (shop / ".agents/skills/nfb-build/SKILL.md").read_text())
            self.assertEqual("old", (shop / ".agents/tools/build.py").read_text())
            self.assertTrue((shop / ".agents/skills/nfb-harness/SKILL.md").exists())
            self.assertFalse((shop / ".agents/tools/check.py").exists())
            self.assertEqual(["skills", "tools"], sorted(p.name for p in (shop / ".agents").iterdir()))
        self.assertEqual("3.99.0", s.install(shop, archive(**{"skills/nfb-build/SKILL.md": "new"})))
        self.assertEqual("new", (shop / ".agents/skills/nfb-build/SKILL.md").read_text())
        self.assertEqual(["skills", "tools"], sorted(p.name for p in (shop / ".agents").iterdir()))

    def test_a_file_that_cannot_be_read_stops_before_the_first_change(self):
        shop = self.root / "shop"
        shop.mkdir()
        (shop / "AGENTS.md").write_bytes(b"r\xe8gles")
        with self.assertRaisesRegex(ValueError, "not UTF-8"):
            s.install(shop, archive())
        self.assertFalse((shop / ".agents").exists())

    def test_a_wrong_archive_changes_nothing(self):
        shop = self.root / "shop"
        (shop / ".agents/skills/nfb-harness").mkdir(parents=True)
        for fetch in (archive(**{"tools/../../../x.py": "bad"}), lambda url: b"not a zip"):
            with self.assertRaises((ValueError, zipfile.BadZipFile)):
                s.install(shop, fetch)
        self.assertTrue((shop / ".agents/skills/nfb-harness").exists())
        (self.root / "adk" / s.PLUGIN).mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, "Git"):
            s.install(self.root / "adk", archive())


if __name__ == "__main__":
    unittest.main()
