import io, json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from scripts.company_profiles import build_news_profiles as module

class NewsCompanyProfileTests(unittest.TestCase):
    def test_feed_parser_keeps_source_url_and_short_snippet(self):
        xml=b"""<?xml version="1.0"?><rss><channel><item>
        <title>Example Corp launches a new battery</title><link>https://publisher.example/a</link>
        <description>Battery production update</description><pubDate>Wed, 17 Dec 2026 01:00:00 GMT</pubDate>
        <source>Example News</source></item></channel></rss>"""
        class Response(io.BytesIO):
            def __enter__(self): return self
            def __exit__(self,*args): self.close()
        with patch.object(module.urllib.request,"urlopen",return_value=Response(xml)):
            rows=module.fetch_feed({"name":"Example Corp","ticker":"123456"})
        self.assertEqual(rows[0]["publisher"],"Example News")
        self.assertEqual(rows[0]["url"],"https://publisher.example/a")
        self.assertIn("Battery production",rows[0]["snippet"])

    def test_one_article_awareness_two_articles_understanding(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            universe=root/"universe.csv"
            universe.write_text('market,ticker,name,sector\nKOSPI,000001,Example Corp,Technology\n',encoding="utf-8")
            out=root/"news_profiles.jsonl"
            status=root/"status.json"
            articles=[{"title":"Example Corp product launch","snippet":"New product","url":"https://a.example/1","publisher":"A","published_at":"2026-12-17"},
                      {"title":"Example Corp sales growth","snippet":"Sales update","url":"https://b.example/2","publisher":"B","published_at":"2026-12-16"},
                      {"title":"KOSDAQ closes lower","snippet":"Broad market update","url":"https://c.example/3","publisher":"C","published_at":"2026-12-15"}]
            with patch.object(module,"UNIVERSE",universe), patch.object(module,"STATUS",status), patch.object(module,"fetch_feed",return_value=articles):
                result=module.build(limit=1,market="KOSPI",out=out,pause=0)
            profile=json.loads(out.read_text(encoding="utf-8").splitlines()[0])
            self.assertEqual(profile["evidence_count"],2)
            self.assertTrue(profile["understanding_eligible"])
            self.assertEqual(result["profiles_understanding_eligible"],1)
            self.assertEqual(profile["source_urls"][0],"https://a.example/1")

if __name__=="__main__": unittest.main()
