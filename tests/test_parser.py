import unittest
from src.llm.client import LLMClient
from src.parser.email_parser import EmailParser

class TestEmailParser(unittest.TestCase):
    def setUp(self):
        self.llm_client = LLMClient()
        self.parser = EmailParser(self.llm_client)
    
    def test_parse_email(self):
        sample_email = """
        #情報セキュリティ管理プラットフォーム（ISMP）からの自動通知です。

        【システム名】
        AggPF試験ツール環境

        【リスクレベル】
        5

        【対象ホスト】
        server2

        ■脆弱性ID　　：62055
        ■タイトル　　：Ubuntu 24.04 LTS などの libcaca にサービス妨害の問題
        ■CVE ID：
        　CVE-2022-0856
        """
        
        result = self.parser.parse(sample_email)
        
        self.assertEqual(result.risk_level, 5)
        self.assertEqual(result.vulnerability_id, "62055")
        self.assertEqual(result.target_hosts, ["server2"])

if __name__ == '__main__':
    unittest.main()
