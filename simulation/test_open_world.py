import json
import tempfile
import unittest
from pathlib import Path
from simulation import open_world as ow

class OpenWorldTests(unittest.TestCase):
    def test_place_configuration_rejects_unknown_occupation_destination(self):
        self.assertTrue(ow.validate_place_configuration())
        with self.assertRaisesRegex(ValueError, "unknown place kind"):
            ow.validate_place_configuration(
                {"주거": ["집"]}, {"학생": "학교"}
            )
        with self.assertRaisesRegex(ValueError, "empty or duplicate"):
            ow.validate_place_configuration(
                {"주거": ["집", "집"]}, {}
            )

    def test_world_initializes_and_advances(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=ow.connect(Path(tmp)/"world.sqlite")
            guests=[
              {"guest_id":"NG-09769","age":44,"region":"광역시","occupation":"학생",
               "annual_income_krw":17000000,"financial_assets_krw":62000000,"debt_krw":2000000,
               "news_interests":["금리·통화정책"],"synthetic":True},
              {"guest_id":"NG-09770","age":35,"region":"광역시","occupation":"직장인",
               "annual_income_krw":45000000,"financial_assets_krw":30000000,"debt_krw":0,
               "synthetic":True},
              {"guest_id":"NG-09771","age":29,"region":"광역시","occupation":"프리랜서",
               "annual_income_krw":32000000,"financial_assets_krw":12000000,"debt_krw":0,
               "synthetic":True},
            ]
            self.assertEqual(ow.initialize(db,guests),3)
            self.assertGreaterEqual(db.execute("SELECT COUNT(*) FROM places").fetchone()[0],50)
            self.assertGreaterEqual(db.execute("SELECT COUNT(*) FROM ties").fetchone()[0],3)
            before=ow.inspect_guest(db,"NG-09769")
            self.assertEqual(before["state"]["appearance"]["provenance"],"synthetic_generated")
            result=ow.advance(db,24)
            self.assertEqual(result["world_tick"],24)
            self.assertGreater(db.execute("SELECT COUNT(*) FROM events").fetchone()[0],0)
            after=ow.inspect_guest(db,"NG-09769")
            self.assertIsNotNone(after)
            self.assertTrue(after["state"]["simulated"])
            db.close()

if __name__=="__main__":
    unittest.main()
