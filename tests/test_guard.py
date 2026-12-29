import json, os, pathlib, shutil, subprocess, sys, tempfile, unittest

SCRIPT = pathlib.Path(__file__).resolve().parent.parent / "scripts" / "guard.py"


def run(payload, env=None):
    return subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(payload), text=True,
                          capture_output=True, env={**os.environ, **(env or {})})


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def lint(self, src):
        pathlib.Path(self.tmp, ".env.example").write_text("API_URL=\n# OPTIONAL_KEY=\n")
        f = os.path.join(self.tmp, "a.ts")
        pathlib.Path(f).write_text(src)
        return run({"cwd": self.tmp, "tool_input": {"file_path": f}}, env={"CLAUDE_PROJECT_DIR": self.tmp})

    def test_missing(self):
        r = self.lint("process.env.STRIPE_KEY")
        self.assertEqual(r.returncode, 2); self.assertIn("STRIPE_KEY", r.stderr)

    def test_known_and_ignored(self):
        self.assertEqual(self.lint("process.env.API_URL; process.env.NODE_ENV; process.env.OPTIONAL_KEY").returncode, 0)


if __name__ == "__main__":
    unittest.main()
