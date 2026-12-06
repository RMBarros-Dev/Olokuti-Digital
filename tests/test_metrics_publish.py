"""Exercise publishing with a local bare remote and a fake GitHub CLI."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "propose_metrics.sh"


class PublishTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.work = root / "work"
        self.remote = root / "remote.git"
        self.log = root / "gh.log"
        self.bin = root / "bin"
        self.bin.mkdir()
        self.git("init", "--bare", str(self.remote), cwd=root)
        self.git("init", "-b", "main", str(self.work), cwd=root)
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        (self.work / "README.md").write_text("original\n")
        (self.work / "README.pt-BR.md").write_text("original\n")
        assets = self.work / "assets" / "metrics"
        assets.mkdir(parents=True)
        (assets / "repository-languages.svg").write_text("<svg/>")
        self.git("add", ".")
        self.git("commit", "-m", "fixture")
        self.git("remote", "add", "origin", str(self.remote))
        self.git("push", "origin", "main")
        self.base = self.git("rev-parse", "HEAD")
        self.addCleanup(self.assert_main_unchanged)
        gh = self.bin / "gh"
        gh.write_text("""#!/bin/sh
printf '%s\n' "$*" >> "$GH_LOG"
case "$1 $2:$SCENARIO" in
  "pr list:existing") echo chore/metrics-refresh-existing ;;
  "pr list:list-error") exit 2 ;;
  "pr list:lost-response")
    case "$*" in *" --head "*) echo "https://example.invalid/pull/1" ;; esac ;;
  "pr create:fail"|"pr create:lost-response") exit 1 ;;
esac
exit 0
""")
        gh.chmod(0o755)

    def git(self, *args, cwd=None):
        return subprocess.run(
            ["git", *args], cwd=cwd or self.work, capture_output=True, text=True, check=True,
        ).stdout.strip()

    def assert_main_unchanged(self):
        self.assertEqual(self.git("ls-remote", "origin", "refs/heads/main").split()[0], self.base)

    def refs(self):
        return self.git("ls-remote", "origin", "refs/heads/chore/metrics-refresh-*")

    def update(self):
        (self.work / "README.md").write_text("updated\n")

    def run_publish(self, scenario="success", token="fixture"):
        env = dict(os.environ, PATH=f"{self.bin}{os.pathsep}{os.environ['PATH']}",
                   GH_TOKEN=token, BASE_BRANCH="main", GH_LOG=str(self.log), SCENARIO=scenario)
        return subprocess.run(
            ["bash", str(SCRIPT)], cwd=self.work, env=env, capture_output=True, text=True,
        )

    def test_unchanged_without_token(self):
        self.assertEqual(self.run_publish(token="").returncode, 0)
        self.assertEqual(self.refs(), "")
        self.assertFalse(self.log.exists())

    def test_missing_token(self):
        self.update()
        self.assertNotEqual(self.run_publish(token="").returncode, 0)
        self.assertEqual(self.refs(), "")

    def test_existing_pr(self):
        self.update()
        self.assertEqual(self.run_publish("existing").returncode, 0)
        self.assertEqual(self.refs(), "")

    def test_failed_initial_lookup(self):
        self.update()
        self.assertNotEqual(self.run_publish("list-error").returncode, 0)
        self.assertEqual(self.refs(), "")

    def test_publish(self):
        self.update()
        result = self.run_publish()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(self.refs().splitlines()), 1)
        self.assertIn("pr create --base main --head chore/metrics-refresh-", self.log.read_text())

    def test_failed_creation_reuses_same_ref_on_retry(self):
        self.update()
        failure = self.run_publish("fail")
        self.assertNotEqual(failure.returncode, 0)
        self.assertIn("Preserved", failure.stdout)
        created = self.refs()
        self.assertEqual(len(created.splitlines()), 1)
        self.git("switch", "main")
        self.update()
        retried = self.run_publish()
        self.assertEqual(retried.returncode, 0, retried.stderr)
        self.assertEqual(self.refs(), created)

    def test_failed_creation_with_visible_pr_recovers(self):
        self.update()
        result = self.run_publish("lost-response")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Metrics PR already exists", result.stdout)

    def test_mismatched_existing_ref_is_never_overwritten(self):
        self.update()
        self.git("add", "README.md")
        tree = self.git("write-tree")
        ref = f"refs/heads/chore/metrics-refresh-{self.base[:12]}-{tree[:12]}"
        self.git("push", "origin", f"HEAD:{ref}")
        previous = self.refs()
        result = self.run_publish()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("It was not changed", result.stdout)
        self.assertEqual(self.refs(), previous)
        self.assertNotIn("pr create", self.log.read_text())

    def test_generated_localized_readme_is_published(self):
        (self.work / "README.pt-BR.md").write_text("atualizado\n")
        result = self.run_publish()
        self.assertEqual(result.returncode, 0, result.stderr)
        ref = self.refs().split()[1]
        translated = self.git("show", f"{ref}:README.pt-BR.md", cwd=self.remote)
        self.assertEqual(translated, "atualizado")


if __name__ == "__main__":
    unittest.main()
