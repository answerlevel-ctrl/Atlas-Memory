import unittest
from unittest.mock import patch
from scripts.news_guests.build_open_world_universe import build

class OpenWorldUniverseBuilderTests(unittest.TestCase):
    @patch("scripts.news_guests.build_open_world_universe.load_nasdaq")
    @patch("scripts.news_guests.build_open_world_universe.load_committed_korea_universe")
    def test_missing_key_uses_korean_snapshot_and_nasdaq(self, korea, nasdaq):
        korea.return_value=[
            {"market":"KOSPI","ticker":"005930","name":"삼성전자"},
            {"market":"KOSDAQ","ticker":"000250","name":"삼천당제약"}]
        nasdaq.return_value=[{"market":"NASDAQ","ticker":"NVDA","name":"NVIDIA"}]
        rows,status=build("")
        self.assertEqual(len(rows),3)
        self.assertEqual(status["missing_markets"],[])
        self.assertTrue(status["complete_three_market_universe"])
        self.assertIn("snapshot",status["krx_status"])

    @patch("scripts.news_guests.build_open_world_universe.load_nasdaq")
    @patch("scripts.news_guests.build_open_world_universe.load_krx")
    def test_key_available_uses_live_krx_api(self, krx, nasdaq):
        krx.return_value=[
            {"market":"KOSPI","ticker":"000001","name":"A"},
            {"market":"KOSDAQ","ticker":"000002","name":"B"}]
        nasdaq.return_value=[{"market":"NASDAQ","ticker":"NVDA","name":"NVIDIA"}]
        rows,status=build("fake-test-key")
        self.assertEqual(len(rows),3)
        self.assertEqual(status["missing_markets"],[])
        self.assertTrue(status["complete_three_market_universe"])

if __name__=="__main__": unittest.main()
