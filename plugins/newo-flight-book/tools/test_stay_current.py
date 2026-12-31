"""python3 -m unittest test_stay_current   (in the folder tools)"""
import io
import json
import os
import pathlib
import tempfile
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

    def test_the_net_is_asked_once_in_twelve_hours_also_without_an_answer(self):
        def broken(url):
            raise OSError("no internet")
        self.assertEqual("", s.published(1000, broken))
        self.assertEqual("", s.published(1000 + s.EVERY - 1, market("99.0.0")))
        self.assertEqual("99.0.0", s.published(1000 + s.EVERY, market("99.0.0")))
        self.assertEqual("99.0.0", s.published(1001 + s.EVERY, broken))
        with mock.patch.dict(os.environ, {"NEWO_FLIGHT_BOOK_UPDATES": "off"}):
            self.assertEqual("", s.published(1000 + 9 * s.EVERY, market("99.0.0")))

    def test_every_place_has_its_own_way(self):
        clone = self.root / "adk"
        (clone / ".git").mkdir(parents=True)
        self.assertIn("pull --ff-only", s.how(clone / "plugins" / "newo-flight-book"))
        self.assertIn("install", s.how(self.root / "shop" / ".agents"))
        self.assertIn("/reload-plugins", s.how(self.root / "cache" / "newo" / "newo-flight-book" / "3.1.0"))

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
