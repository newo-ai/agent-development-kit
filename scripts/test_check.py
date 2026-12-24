"""python3 -m unittest test_check   (in the folder scripts)

The forbidden samples are put together at run time, so that this file itself passes the check."""
import contextlib
import io
import pathlib
import subprocess
import tempfile
import unittest
from unittest import mock

import check

SKILL = "---\nname: %s\ndescription: %s\n---\nText\n"


class Repository(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name).resolve()
        patch = mock.patch.object(check, "ROOT", self.root)
        patch.start()
        self.addCleanup(patch.stop)
        check._anchor_cache.clear()

    def write(self, path, text):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))

    def problems(self, which):
        found = []
        which(found)
        return found


class Links(Repository):
    def links(self, text):
        self.write("docs/page.md", text)
        self.write("docs/other.md", "# The Title\n\n## Q&A: `now`\n\n## Twice\n\n## Twice\n\n<a name=\"own-name\"></a>\n\n```\n# Not a heading\n```\n")
        check._anchor_cache.clear()
        return self.problems(check.check_links)

    def test_good_links_pass(self):
        for link in ("other.md", "/docs/other.md", "other.md#the-title", "other.md#qa-now", "other.md#twice-1", "other.md#own-name",
                     "../docs/", "https://example.com/x", "mailto:a", "#here", 'other.md "Title"'):
            with self.subTest(link=link):
                self.assertEqual(self.links("# Here\n\n[x](%s)\n" % link), [])

    def test_wrong_links_are_named_with_file_and_line(self):
        for link, reason in (("gone.md", "broken link to gone.md"), ("other.md#gone", "no heading for #gone"),
                             ("other.md#not-a-heading", "no heading"), ("#gone", "no heading"), ("../../x.md", "leaves the repository")):
            with self.subTest(link=link):
                found = self.links("# Here\n\n[x](%s)\n" % link)
                self.assertEqual(len(found), 1)
                self.assertTrue(found[0].startswith("docs/page.md:3: "), found)
                self.assertIn(reason, found[0])

    def test_code_is_not_a_link(self):
        self.assertEqual(self.links("`[x](gone.md)`\n\n```\n[x](gone.md)\n```\n"), [])


class Skills(Repository):
    def skill(self, name="do-it", description="Does it. Use when asked.", folder="do-it", text=None):
        self.write("skills/%s/SKILL.md" % folder, text or SKILL % (name, description))
        return self.problems(check.check_skills)

    def test_a_right_skill_passes(self):
        self.assertEqual(self.skill(), [])
        self.assertEqual(self.skill(description='"Quoted: with a colon"'), [])

    def test_each_wrong_front_matter_is_reported(self):
        for options, reason in (({"name": "other"}, "does not match the folder"), ({"name": "Do_It", "folder": "Do_It"}, "lowercase"),
                                ({"description": ""}, "empty"), ({"description": "x" * 1025}, "the limit is 1024"),
                                ({"description": "Use when: asked"}, "not valid YAML"), ({"description": '"open'}, "not closed"),
                                ({"description": ">"}, "one-line"), ({"text": "No front matter"}, "no front matter")):
            with self.subTest(**options):
                self.assertIn(reason, " ".join(self.skill(**options)))

    def test_the_skills_of_plugins_are_read_too(self):
        self.write("plugins/one/skills/two/SKILL.md", SKILL % ("three", "Text"))
        self.assertIn("plugins/one/skills/two/SKILL.md", self.problems(check.check_skills)[0])


class Public(Repository):
    SAMPLES = {
        "private key": "-----BEGIN RSA " + "PRIVATE KEY-----", "GitHub token": "ghp" + "_" + "a1" * 18, "Slack token": "xox" + "b-1234567890-abc",
        "AWS key": "AKIA" + "ABCDEFGH12345678", "Google API key": "AIza" + "a" * 35, "OpenAI or Anthropic key": "sk-" + "ant-" + "a1" * 15,
        "JWT": "eyJ" + "a" * 12 + ".eyJ" + "b" * 12 + "." + "c" * 12, "bearer token": "Bearer " + "a1" * 15,
        "customer IDN": "C_" + "NE_" + "12AB34CD", "email address": "jane" + "@" + "olive-bistro.com"}

    def test_every_forbidden_kind_is_found_and_its_value_is_never_printed(self):
        self.assertEqual(set(self.SAMPLES), {label for label, _ in check.FORBIDDEN})  # a new pattern needs a sample here
        for label, value in self.SAMPLES.items():
            with self.subTest(label=label):
                self.write("notes.txt", "first line\nvalue %s here\n" % value)
                self.assertEqual(self.problems(check.check_public), ["notes.txt:2: " + label])

    def test_placeholders_and_public_addresses_pass(self):
        self.write("notes.md", "C_NE_EXAMPLE C_XX_ABC12345 you@example.com info@yourbusiness.com support" + "@newo.ai\n"
                   "Authorization: Bearer $NEWO_TOKEN\nBearer <the token you got from the login page>\n" + self.SAMPLES["GitHub token"] + "...\n")
        self.assertEqual(self.problems(check.check_public), [])

    def test_files_that_hold_credentials_are_reported_by_name(self):
        for path, wrong in ((".env", 1), ("a/.env.local", 1), (".env.example", 0), ("server.pem", 1), ("a/id.key", 1), ("keyboard.md", 0)):
            with self.subTest(path=path):
                self.write(path, "x")
                self.assertEqual(len(self.problems(check.check_public)), wrong)
                (self.root / path).unlink()

    def test_a_binary_file_is_skipped(self):
        self.write("picture.png", b"\x89PNG\0" + self.SAMPLES["AWS key"].encode())
        self.assertEqual(self.problems(check.check_public), [])


class Run(Repository):
    def run_all(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            return check.main(), out.getvalue()

    def test_the_exit_code_says_whether_something_was_found(self):
        self.write("README.md", "# Title\n")
        self.assertEqual(self.run_all(), (0, "All checks passed\n"))
        self.write("README.md", "[x](gone.md)\n")
        code, out = self.run_all()
        self.assertEqual((code, out.splitlines()[-1]), (1, "1 problem(s)"))

    def test_only_files_of_git_count_when_there_is_git(self):
        self.write("README.md", "# Title\n")
        self.write("local.md", "[x](gone.md)\n")
        for command in (["init", "-q"], ["add", "README.md"]):
            subprocess.run(["git", *command], cwd=self.root, check=True)
        self.assertEqual(self.run_all()[0], 0)
        subprocess.run(["git", "add", "local.md"], cwd=self.root, check=True)
        self.assertEqual(self.run_all()[0], 1)


if __name__ == "__main__":
    unittest.main()
