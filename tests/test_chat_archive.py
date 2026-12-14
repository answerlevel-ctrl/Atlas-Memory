import json, tempfile, unittest
from pathlib import Path
from scripts.chat_archive import import_export, search

class ArchiveTests(unittest.TestCase):
    def test_import_deduplicate_and_search(self):
        fixture=[{"id":"c1","title":"Atlas project","create_time":1,"mapping":{
          "n1":{"parent":None,"message":{"id":"m1","author":{"role":"user"},"create_time":2,
            "content":{"parts":["I want a searchable long-term memory for my research."]}}},
          "n2":{"parent":"n1","message":{"id":"m2","author":{"role":"assistant"},"create_time":3,
            "content":{"parts":["We should preserve source provenance and history."]}}}
        }}]
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/"conversations.json"; db=Path(d)/"archive.sqlite3"
            src.write_text(json.dumps(fixture),encoding="utf-8")
            first=import_export(src,db); second=import_export(src,db)
            self.assertEqual(first["messages_added"],2)
            self.assertEqual(second["messages_added"],0)
            hits=search(db,"searchable memory")
            self.assertEqual(len(hits),1)
            self.assertIn("long-term memory",hits[0]["text"])
if __name__=="__main__": unittest.main()
