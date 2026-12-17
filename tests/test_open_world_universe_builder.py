import unittest
from unittest.mock import patch
from scripts.news_guests.build_open_world_universe import build

class OpenWorldUniverseBuilderTests(unittest.TestCase):
    @patch("scripts.news_guests.build_open_world_universe.load_nasdaq")
    def test_missing_krx_key_still_builds_honest_partial_world(self, nasdaq):
        nasdaq.return_value=[{"market":"NASDAQ","ticker":"NVDA","name":"NVIDIA"}]
        rows,status=build("")
        self.assertEqual(len(rows),1)
        self.assertEqual(status["missing_markets"],["KOSDAQ","KOSPI"])
        self.assertFalse(status["complete_three_market_universe"])
        self.assertIn("not configured",status["krx_status"])

    @patch("scripts.news_guests.build_open_world_universe.load_nasdaq")
    @patch("scripts.news_guests.build_open_world_universe.load_krx")
    def test_key_available_builds_three_market_universe(self, krx, nasdaq):
        krx.return_value=[
            {"market":"KOSPI","ticker":"000001","name":"A"},
            {"market":"KOSDAQ","ticker":"000002","name":"B"}]
        nasdaq.return_value=[{"market":"NASDAQ","ticker":"NVDA","name":"NVIDIA"}]
        rows,status=build("fake-test-key")
        self.assertEqual(len(rows),3)
        self.assertEqual(status["missing_markets"],[])
        self.assertTrue(status["complete_three_market_universe"])

if __name__=="__main__": unittest.main()
