import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'check_delivery.py'


class DeliveryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.env = {
            'PATH': os.environ['PATH'], 'HOME': temp.name, 'TMPDIR': temp.name,
            'GIT_CONFIG_NOSYSTEM': '1', 'GIT_ALLOW_PROTOCOL': 'file',
            'GIT_AUTHOR_NAME': 'Test', 'GIT_COMMITTER_NAME': 'Test',
            'GIT_AUTHOR_EMAIL': 'test@example.com', 'GIT_COMMITTER_EMAIL': 'test@example.com',
        }
        self.origin = Path(temp.name) / 'origin'
        self.repo = Path(temp.name) / 'repo'
        self.git(temp.name, 'init', '-b', 'master', self.origin)
        self.git(self.origin, 'commit', '--allow-empty', '-m', 'base')
        self.git(temp.name, 'clone', '-q', self.origin, self.repo)
        self.git(self.repo, 'switch', '-q', '-c', 'feature')
        (self.repo / 'file').write_text('feature\n')
        self.git(self.repo, 'add', 'file')
        self.git(self.repo, 'commit', '-m', 'feature')

    def git(self, repo, *args):
        result = subprocess.run(['git', *args], cwd=repo, env=self.env, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def assert_exit(self, expected, *args):
        result = subprocess.run([sys.executable, '-B', SCRIPT, '--repo', self.repo, *args],
                                cwd=self.repo, env=self.env, text=True, capture_output=True)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        if expected == 1:
            self.assertEqual(result.stderr, '')  # 排除未捕获异常导致的退出码 1
        return result

    def test_remote_default_overrides_stale_tracking_head(self):
        self.git(self.origin, 'branch', '-m', 'main')
        self.assertIn('origin/main (', self.assert_exit(0).stdout)

    def test_unknown_default_requires_explicit_target(self):
        self.git(self.origin, 'checkout', '--detach', '-q')
        self.assertIn('--target', self.assert_exit(2).stderr)
        self.assert_exit(0, '--target', 'master')

    def test_single_commit_passes(self):
        self.assert_exit(0)

    def test_fetches_and_rejects_advanced_target(self):
        self.git(self.origin, 'commit', '--allow-empty', '-m', 'upstream')
        latest = self.git(self.origin, 'rev-parse', 'master')
        self.assertNotEqual(self.git(self.repo, 'rev-parse', 'origin/master'), latest)
        self.assert_exit(1)
        self.assertEqual(self.git(self.repo, 'rev-parse', 'origin/master'), latest)

    def test_rejects_tree_change_during_rewrite(self):
        before = self.git(self.repo, 'rev-parse', 'HEAD')
        (self.repo / 'file').write_text('changed\n')
        self.git(self.repo, 'commit', '-a', '--amend', '--no-edit')
        self.assert_exit(1, '--before', before)

    def test_unreachable_remote_blocks_despite_cached_target(self):
        self.origin.rename(self.origin.with_name('offline'))
        self.assertEqual(self.git(self.repo, 'rev-parse', 'origin/master'),
                         self.git(self.repo, 'rev-parse', 'HEAD^'))
        self.assert_exit(2)


if __name__ == '__main__':
    unittest.main()
