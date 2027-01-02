"""Runs the tests of promote_agent.mjs, which are written in the language of the tool."""
import pathlib
import shutil
import subprocess
import unittest

HERE = pathlib.Path(__file__).parent


class PromoteAgent(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node.js is not on this computer")
    def test_the_move_to_production(self):
        done = subprocess.run(["node", "--test", str(HERE / "promote_agent.test.mjs")], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(done.returncode, 0, done.stdout[-6000:] + done.stderr[-2000:])


if __name__ == "__main__":
    unittest.main()
