import json
from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/build.py'


class Links(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links = []
        self.headers = []
        self.header = None
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        if tag == 'header':
            self.header = dict(attrs).get('id', 'fallback')
        if tag == 'a':
            self.links.append(dict(attrs))
            self.headers.append(self.header)

    def handle_endtag(self, tag):
        if tag == 'header':
            self.header = None


class DirectoryBuild(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / 'scripts').mkdir()
        shutil.copyfile(SCRIPT, self.root / 'scripts/build.py')
        shutil.copyfile(SCRIPT.with_name('directory_nav.py'), self.root / 'scripts/directory_nav.py')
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

    def test_adds_a_return_link_on_every_published_html_page(self):
        nested = self.project / 'chapters'
        nested.mkdir()
        (nested / 'two.html').write_text('<body><header class="book"></header><p>Two</p></body>')

        result = self.build()

        self.assertEqual(result.returncode, 0, result.stderr)
        for route in ['index.html', 'chapters/two.html']:
            output = self.root / '.site/lantern' / route
            self.assertEqual([a.get('href') for a in Links(output).links], ['/'])
            self.assertIn('Games Arcade', output.read_text())
        self.assertEqual(Links(nested / 'two.html').links, [])

    def test_keeps_a_custom_header_link_and_localizes_its_destination(self):
        source = """<!doctype html><head><script>const demo = '<header>';</script></head>
        <body><header><a class="return" data-directory-home href="https://games.chrisdegruijter.com/">
        Back to the collection</a></header></body>"""
        (self.project / 'index.html').write_text(source)

        result = self.build()

        self.assertEqual(result.returncode, 0, result.stderr)
        page = self.root / '.site/lantern/index.html'
        self.assertEqual([(a.get('href'), a.get('class')) for a in Links(page).links], [('/', 'return')])
        self.assertIn('Back to the collection', page.read_text())
        self.assertIn("const demo = '<header>';", page.read_text())

    def test_footer_and_hidden_header_markup_cannot_suppress_a_visible_return_link(self):
        ahref = '<a data-directory-home href="https://games.chrisdegruijter.com/">Directory</a>'
        cases = [
            '<footer>' + ahref + '</footer>',
            '<header hidden id="hidden">' + ahref + '</header>',
            '<div aria-hidden="true"><header id="hidden">' + ahref + '</header></div>',
            '<div inert><header id="hidden">' + ahref + '</header></div>',
            '<template><header id="hidden">' + ahref + '</header></template>',
            '<noscript><header id="hidden">' + ahref + '</header></noscript>',
            '<header id="visible"><span hidden>' + ahref + '</span></header>',
        ]
        for fragment in cases:
            with self.subTest(fragment=fragment):
                (self.project / 'index.html').write_text('<body>' + fragment + '</body>')

                result = self.build()

                self.assertEqual(result.returncode, 0, result.stderr)
                links = Links(self.root / '.site/lantern/index.html')
                self.assertIn('https://games.chrisdegruijter.com/', [a.get('href') for a in links.links])
                local = [h for h, attrs in zip(links.headers, links.links) if attrs.get('href') == '/']
                expected = 'visible' if fragment.startswith('<header id="visible"><span hidden>') else 'fallback'
                self.assertEqual(local, [expected])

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
