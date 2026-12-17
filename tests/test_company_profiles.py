import io, json, tempfile, unittest, zipfile
from pathlib import Path
from unittest.mock import patch
from scripts.company_profiles.build_opendart_profiles import (
    clean_xml_text, extract_business_section, build
)

class CompanyProfileBuilderTests(unittest.TestCase):
    def test_extracts_business_section_from_report_text(self):
        text="I. 회사의 개요 회사정보. II. 사업의 내용 당사는 반도체 장비를 제조한다. III. 재무에 관한 사항."
        section=extract_business_section(text)
        self.assertIn("당사는 반도체 장비를 제조한다",section)
        self.assertNotIn("I. 회사의 개요",section)

    def test_reads_zipped_dart_xml(self):
        buff=io.BytesIO()
        with zipfile.ZipFile(buff,"w") as z:
            z.writestr("report.xml","<ROOT><TITLE>사업의 내용</TITLE><P>제품 제조 및 판매</P></ROOT>")
        text=clean_xml_text(buff.getvalue())
        self.assertIn("사업의 내용",text)
        self.assertIn("제품 제조 및 판매",text)

    def test_missing_key_is_explicit_and_writes_status(self):
        from unittest.mock import patch
        import scripts.company_profiles.build_opendart_profiles as module
        with tempfile.TemporaryDirectory() as d:
            status=Path(d)/"build_status.json"
            with patch.object(module,"STATUS",status):
                result=build("",50,"",Path(d)/"profiles.jsonl",0)
            self.assertEqual(result["status"],"blocked_missing_api_key")
            self.assertTrue(status.exists())
            self.assertFalse((Path(d)/"profiles.jsonl").exists())

if __name__=="__main__": unittest.main()
