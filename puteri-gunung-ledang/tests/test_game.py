import unittest
from pathlib import Path
from shutil import which

from playwright.sync_api import sync_playwright


GAME_URL = (Path(__file__).resolve().parents[1] / 'dist' / 'index.html').as_uri()
# A centered sweep and the full number of offerings demanded at each stop.
CONDITIONS = [(1000, 1), (800, 1), (600, 7), (550, 7), (650, 7), (600, 7), (800, 1)]


class TestLedangQuest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.addClassCleanup(cls.playwright.stop)
        cls.browser = cls.playwright.chromium.launch(executable_path=which('google-chrome'))
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.page = self.browser.new_page(has_touch=True)
        self.addCleanup(self.page.close)
        self.page_errors = []
        self.page.on('pageerror', lambda exc: self.page_errors.append(str(exc)))
        self.page.clock.install(time='2026-01-01T12:00:00Z')
        self.page.goto(GAME_URL)
        self.page.clock.pause_at('2026-01-01T12:01:00Z')
        self.game = self.page.locator('#game')
        self.action = self.page.locator('#action')
        self.ending = self.page.locator('#ending')
        self.replay = self.page.locator('#replay')

    def tearDown(self):
        self.assertEqual(self.page_errors, [])

    def assert_round(self, phase, stage, count=None):
        self.assertEqual(self.game.get_attribute('data-phase'), phase)
        self.assertEqual(self.game.get_attribute('data-stage'), str(stage))
        if count is not None:
            self.assertEqual(self.game.get_attribute('data-count'), str(count))
        won = phase == 'won'
        self.assertEqual(self.ending.is_visible(), won)
        self.assertEqual(self.action.is_visible(), not won)
        status = self.ending if won else self.page.locator('#status')
        self.assertTrue(status.inner_text().strip())

    def hit(self, milliseconds):
        self.page.clock.run_for(milliseconds)
        self.page.keyboard.press('Space')

    def reach_first_collection(self):
        self.action.click(force=True)
        self.hit(1000)
        self.action.click(force=True)
        self.hit(800)
        self.action.click(force=True)
        self.assert_round('moving', 2, 0)

    def test_all_seven_conditions_are_required_to_win_and_replay_starts_fresh(self):
        self.assert_round('ready', 0)
        for stage, (center_time, quota) in enumerate(CONDITIONS):
            with self.subTest(stage=stage):
                self.action.click(force=True)
                self.assert_round('moving', stage)
                for count in range(1, quota):
                    self.hit(center_time)
                    self.assert_round('moving', stage, count)
                self.hit(center_time)
                self.assert_round('won' if stage == 6 else 'landed', stage, quota)

        self.page.reload()
        self.assert_round('won', 6, 1)
        self.replay.focus()
        self.page.keyboard.press('Enter')
        self.assert_round('moving', 0, 0)

    def test_final_seal_opens_the_ending_on_a_phone_after_a_miss(self):
        self.page.set_viewport_size({'width': 320, 'height': 650})
        self.page.evaluate("""localStorage.setItem('ledang.seven-conditions.v1',
            JSON.stringify({stage: 6, count: 0, misses: 1}))""")
        self.page.reload()
        self.assert_round('ready', 6)

        self.action.tap(force=True)
        self.hit(30)
        self.assert_round('missed', 6)
        self.action.tap(force=True)
        self.page.clock.run_for(800)
        self.action.tap(force=True)

        self.assert_round('won', 6)
        art = self.ending.get_by_role('img')
        self.assertTrue(art.is_visible())
        self.assertTrue(art.evaluate('async image => { await image.decode(); return image.naturalWidth > 0; }'))
        self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
        self.assertTrue(self.replay.is_visible())
        self.replay.tap(force=True)
        self.assert_round('moving', 0, 0)

    def test_partially_filled_trays_survive_miss_and_refresh(self):
        self.reach_first_collection()
        self.hit(600)
        self.hit(600)

        self.hit(30)
        self.assert_round('missed', 2, 2)
        self.action.click(force=True)
        self.hit(600)
        self.assert_round('moving', 2, 3)

        self.page.reload()
        self.assert_round('ready', 2, 3)
        self.action.click(force=True)
        for _ in range(4):
            self.hit(600)
        self.assert_round('landed', 2, 7)
        self.page.reload()
        self.assert_round('landed', 2, 7)
        self.action.click(force=True)
        self.assert_round('moving', 3, 0)

    def test_touch_at_phone_width_lands_the_golden_bridge(self):
        self.page.set_viewport_size({'width': 320, 'height': 650})
        self.action.scroll_into_view_if_needed()
        rect = self.action.bounding_box()
        self.assertIsNotNone(rect)
        self.assertGreaterEqual(rect['x'], 0)
        self.assertLessEqual(rect['x'] + rect['width'], 320)
        self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth <= innerWidth'))

        self.action.tap(force=True)
        self.page.clock.run_for(1000)
        self.action.tap(force=True)
        self.assert_round('landed', 0)


if __name__ == '__main__':
    unittest.main()
