import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/build.py'


class DirectoryBuild(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / 'scripts').mkdir()
        shutil.copyfile(SCRIPT, self.root / 'scripts/build.py')
        (self.root / 'directory').mkdir()
        (self.root / 'directory/index.html').write_text('__DIRECTORY_CATALOG__')
        self.project = self.root / 'lantern/dist'
        self.project.mkdir(parents=True)
        (self.project / 'index.html').write_text('<title>Paper Lantern</title>')
        (self.root / 'lantern/private.txt').write_text('unpublished notes')

    def build(self):
        return subprocess.run([sys.executable, 'scripts/build.py'], cwd=self.root,
                              capture_output=True, text=True)

    def test_discovers_new_project_and_publishes_its_browser_assets(self):
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        site = self.root / '.site'
        self.assertEqual(json.loads((site / 'index.html').read_text())[0]['title'], 'Paper Lantern')
        self.assertTrue((site / 'lantern/index.html').is_file())
        self.assertFalse((site / 'lantern/private.txt').exists())

    def test_stale_project_is_removed_on_next_build(self):
        self.assertEqual(self.build().returncode, 0)
        shutil.rmtree(self.root / 'lantern')
        self.assertEqual(self.build().returncode, 0)
        self.assertFalse((self.root / '.site/lantern').exists())
        self.assertEqual(json.loads((self.root / '.site/index.html').read_text()), [])

    def test_rejects_linked_assets_before_reading_them(self):
        (self.project / 'other.js').symlink_to(self.root / 'lantern/private.txt')
        self.assertNotEqual(self.build().returncode, 0)
        self.assertFalse((self.root / '.site/lantern/other.js').exists())


if __name__ == '__main__':
    unittest.main()
