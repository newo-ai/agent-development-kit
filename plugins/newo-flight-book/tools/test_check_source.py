"""python3 -m unittest test_check_source   (in the folder tools)"""
import pathlib
import subprocess
import sys
import tempfile
import unittest

TOOL = pathlib.Path(__file__).resolve().parent / "check_source.py"


def run(source=None, env=None):
    with tempfile.TemporaryDirectory() as folder:
        args = [sys.executable, *(["-X", "utf8=0"] if env else []), str(TOOL)]
        if source is not None:
            file = pathlib.Path(folder) / "source.md"
            file.write_text(source, encoding="utf-8")
            args.append(str(file))
        return subprocess.run(args, capture_output=True, text=True, env=env, encoding="utf-8", errors="replace")


class CheckSource(unittest.TestCase):
    def sentence(self):
        """A real sentence of a skill, so that the test follows the skills when they change."""
        text = (TOOL.parent.parent / "skills/nfb-harness/SKILL.md").read_text(encoding="utf-8")
        return next(line for line in text.split("\n") if line.isascii() and line[:1].isalpha() and line.count(".") == 1
                    and line.endswith(".") and len(line) > 40 and ":" not in line)

    def test_a_sentence_of_the_skills_is_found_through_docs_escapes_and_marks(self):
        done = run("1\\. **%s**\n" % self.sentence().replace("-", "\\-"))
        self.assertEqual((done.returncode, done.stdout.split(",")[0]), (0, "1 sentences checked"), done.stdout)

    def test_a_missing_sentence_is_listed_and_fails(self):
        done = run(self.sentence() + "\n\nThe purple walrus signs every contract on a Sunday.\n")
        self.assertEqual(done.returncode, 1)
        self.assertIn("2 sentences checked, 1 not in the skills", done.stdout)
        self.assertIn("- The purple walrus signs every contract on a Sunday.", done.stdout)

    def test_an_empty_export_is_not_a_pass(self):
        self.assertNotEqual(run("\n").returncode, 0)

    def test_works_where_the_system_does_not_read_utf8(self):
        done = run("Zoë’s café – ein schöner Satz.\n", env={"LC_ALL": "C", "PYTHONCOERCECLOCALE": "0"})
        self.assertNotIn("Traceback", done.stderr)
        self.assertIn("1 not in the skills", done.stdout)

    def test_without_a_file_it_explains_itself(self):
        done = run()
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("Usage", done.stderr)


if __name__ == "__main__":
    unittest.main()
