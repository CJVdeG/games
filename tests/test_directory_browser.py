"""Exercise the built Worker assets at a local HTTP origin."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import re
from pathlib import Path
from shutil import which
from threading import Thread
import unittest
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class Assets(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


class DirectoryBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Assets, directory=ROOT / '.site'))
        cls.addClassCleanup(cls.server.server_close)
        Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.addClassCleanup(cls.server.shutdown)
        cls.origin = 'http://127.0.0.1:' + str(cls.server.server_port)
        runner = sync_playwright().start()
        cls.addClassCleanup(runner.stop)
        cls.browser = runner.chromium.launch(executable_path=which('google-chrome'))
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.page = self.browser.new_page()
        self.addCleanup(self.page.close)
        self.page.goto(self.origin)
        self.entries = json.loads(self.page.locator('#catalog').text_content())

    def test_random_button_can_launch_each_listed_project(self):
        for index, entry in enumerate(self.entries):
            with self.subTest(project=entry['slug']):
                self.page.goto(self.origin)
                self.page.evaluate('(value) => { Math.random = () => value }',
                                   (index + 0.5) / len(self.entries))
                self.page.get_by_role('button', name='random', exact=False).click()
                self.assertEqual(urlsplit(self.page.url).path, '/' + entry['slug'] + '/')
                self.assertTrue(self.page.locator('h1').first.is_visible())

    def test_mobile_lists_each_project_and_links_to_the_sibling_site(self):
        self.page.set_viewport_size({'width': 360, 'height': 800})
        for entry in self.entries:
            link = self.page.locator(f'a[href="/{entry["slug"]}/"]').first
            self.assertTrue(link.is_visible())
        host = json.loads((ROOT / 'wrangler.jsonc').read_text())['routes'][0]['pattern']
        sibling = 'games' if host.startswith('experiments.') else 'experiments'
        self.assertTrue(self.page.locator(f'a[href="https://{sibling}.chrisdegruijter.com/"]').first.is_visible())
        self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth <= innerWidth'))


    def test_each_project_header_returns_visitors_to_this_directory(self):
        self.page.set_viewport_size({'width': 320, 'height': 700})
        for entry in self.entries:
            with self.subTest(project=entry['slug']):
                self.page.goto(f"{self.origin}/{entry['slug']}/")
                home = self.page.locator('header a[href="/"]').and_(
                    self.page.get_by_role('link', name=re.compile(r'\S'))
                ).first
                self.assertTrue(home.is_visible())
                box = home.bounding_box()
                self.assertGreaterEqual(box['x'], 0)
                self.assertLessEqual(box['x'] + box['width'], 320)
                home.focus()
                self.page.keyboard.press('Enter')
                self.page.wait_for_url(self.origin + '/')
                self.assertTrue(self.page.get_by_role('button', name='random', exact=False).is_visible())


if __name__ == '__main__':
    unittest.main()
