import unittest
from scripts.news_guests.simulate_individual_ledger import hypothetical_budget_krw, build_ledger
class IndividualLedgerTests(unittest.TestCase):
 def test_budget_bounds_and_extremes(self):
  b={"guest_id":"NG-X","financial_assets_krw":100_000_000,"base_cash_preference":.5,"risk_tolerance":50,"debt_stress":50}
  self.assertEqual(hypothetical_budget_krw({**b,"financial_assets_krw":0}),0)
  self.assertEqual(hypothetical_budget_krw({**b,"base_cash_preference":1}),0)
  self.assertEqual(hypothetical_budget_krw({**b,"debt_stress":100}),0)
  self.assertLessEqual(hypothetical_budget_krw(b),1_000_000)
  with self.assertRaises(ValueError): hypothetical_budget_krw({**b,"base_cash_preference":1.5})
 def test_exactly_one_row_per_guest_and_reproducible(self):
  gs=[]
  for i in range(10000):
   gs.append({"guest_id":f"NG-{i+1:05d}","synthetic":True,"portfolio":["국내주식","미국주식","ETF"],
    "news_interests":["AI·반도체","주식·기업실적"],"risk_tolerance":75,"debt_stress":20,"news_attention":90,
    "financial_literacy":75,"financial_assets_krw":500_000_000,"base_cash_preference":.1,"risk_label":"높음",
    "age":35,"occupation":"사무직","source_trust":75,"loss_aversion":35,"investing_experience":"중급"})
  ev={"news_id":"TEST","signals":{"export_industry":.8},"market_snapshot":{"usd_krw_close":1350}}
  a,sa=build_ledger(gs,ev,17); b,sb=build_ledger(gs,ev,17)
  self.assertEqual(len(a),10000); self.assertEqual(len({x["guest_id"] for x in a}),10000)
  self.assertEqual(a,b); self.assertEqual(sa,sb)
  self.assertEqual(sum(x["hypothetical_amount_krw_equivalent"] for x in a),sa["hypothetical_buy_amount_krw"])
  self.assertTrue(all(x["amount_basis"].startswith("hypothetical_scenario") for x in a))
if __name__=="__main__": unittest.main()
