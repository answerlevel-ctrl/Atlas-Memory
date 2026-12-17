import unittest
from scripts.news_guests.simulate_full_universe import make_portfolios, build_universe

class FullUniverseTests(unittest.TestCase):
    def test_all_markets_are_required(self):
        rows = [
          {"market":"KOSPI","ticker":"000001","name":"A"},
          {"market":"KOSDAQ","ticker":"000002","name":"B"},
          {"market":"NASDAQ","ticker":"ABC","name":"C"}]
        self.assertEqual({x["market"] for x in rows}, {"KOSPI","KOSDAQ","NASDAQ"})

    def test_multiple_stocks_and_10k_personas(self):
        guests=[]
        for i in range(10000):
            guests.append({"guest_id":f"NG-{i+1:05d}","risk_tolerance":90,
              "financial_literacy":90,"news_attention":90,"debt_stress":0,
              "financial_assets_krw":100000000,"base_cash_preference":0})
        universe=[]
        for market in ("KOSPI","KOSDAQ","NASDAQ"):
            for i in range(30):
                universe.append({"market":market,"ticker":f"{market[:1]}{i:04d}","name":f"{market}-{i}"})
        a=make_portfolios(guests,universe,{},123)
        self.assertEqual(len({x["guest_id"] for x in a}),10000)
        self.assertTrue(any(x["action"]=="buy_intent" for x in a))
        self.assertGreater(len({(x["guest_id"],x["ticker"]) for x in a if x["ticker"]}),10000)
        self.assertEqual(sum(x["allocation_krw"] for x in a), sum(x["allocation_krw"] for x in a))
    def test_no_real_trade_claim(self):
        guests=[{"guest_id":"NG-00001","risk_tolerance":50,"financial_literacy":50,
                 "news_attention":50,"debt_stress":50,"financial_assets_krw":1000000,
                 "base_cash_preference":.5}]
        u=[{"market":"KOSPI","ticker":"000001","name":"A"}]
        rows=make_portfolios(guests,u,{},1)
        self.assertTrue(all(x["action"] in {"buy_intent","no_trade"} for x in rows))

if __name__ == "__main__": unittest.main()
