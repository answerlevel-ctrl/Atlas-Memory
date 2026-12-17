import csv, json, tempfile, unittest
from pathlib import Path
from scripts.news_guests.simulate_open_world import load_profiles, load_universe, simulate

class OpenWorldTests(unittest.TestCase):
    def setUp(self):
        self.guests=[{"guest_id":f"NG-{i:05d}","region":"수도권","occupation":"사무직",
            "annual_income_krw":40000000,"financial_literacy":75,"news_attention":80,
            "news_interests":["AI·반도체"]} for i in range(1,101)]
        self.universe=[{"market":"KOSPI","ticker":"000001","name":"샘플전자","sector":"AI·반도체"},
            {"market":"NASDAQ","ticker":"NVDA","name":"NVIDIA","sector":"AI·반도체"},
            {"market":"KOSDAQ","ticker":"000002","name":"샘플바이오","sector":"바이오"}]

    def test_unverified_profile_teaches_no_business_facts(self):
        profiles={("NASDAQ","NVDA"):{"business_description":"GPU and accelerated computing",
            "key_facts":["GPU products"],"source_url":"https://example.com","as_of":"2026-12-01",
            "business_description":"GPU and accelerated computing from a primary filing.",
            "verification_status":"verified"}}
        agents,knowledge,summary=simulate(self.guests,self.universe,profiles,{},days=5,seed=7)
        self.assertEqual(len(agents),100)
        self.assertTrue(all(x["synthetic"] for x in agents))
        self.assertTrue(all(x["understanding"]==0 for x in knowledge if x["ticker"]!="NVDA"))
        self.assertGreater(summary["agents_with_company_awareness"],0)

    def test_verified_profiles_can_be_learned(self):
        profiles={("NASDAQ","NVDA"):{"business_description":"GPU and accelerated computing from a primary filing.",
            "key_facts":["GPU products"],"source_url":"https://example.com","as_of":"2026-12-01",
            "verification_status":"verified"}}
        _,knowledge,summary=simulate(self.guests,self.universe,profiles,{},days=20,seed=99)
        learned=[x for x in knowledge if x["ticker"]=="NVDA" and x["understanding"]>0]
        self.assertTrue(learned)
        self.assertIn("primary filing",learned[0]["business_excerpt"])
        self.assertEqual(learned[0]["profile_source_url"],"https://example.com")

    def test_profile_requires_source_and_date(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"p.jsonl"
            p.write_text(json.dumps({"market":"NASDAQ","ticker":"NVDA","business_description":"GPU",
                "verification_status":"verified"})+"\n",encoding="utf-8")
            self.assertEqual(load_profiles(p),{})

if __name__=="__main__": unittest.main()
