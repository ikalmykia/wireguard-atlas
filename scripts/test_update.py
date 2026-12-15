import unittest, importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location("update_data", Path(__file__).with_name("update-data.py"))
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
class Tests(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(m.normalize(["8.8.8.1/24","8.8.8.2","0.0.0.0/0","bad","10.0.0.0/8"]),["8.8.8.0/24"])
    def test_gist_sections(self):
        fixture="Meta (Instagram, Facebook)\n// Узлы\n157.240.1.1, 157.240.1.2\n// ChatGPT\n104.18.35.28\nUnknown section\n8.8.8.8\n# Все адреса\nroute ADD 8.8.4.4 MASK 255.255.255.255 0.0.0.0"
        self.assertEqual(set(m.parse_gist(fixture)),{"Meta / Instagram / Facebook","ChatGPT / OpenAI"})
        self.assertEqual(m.parse_gist(fixture)["ChatGPT / OpenAI"],["104.18.35.28/32"])
    def test_dns_retains_failed_answers_and_removes_negative_answers(self):
        old={"records":{"a.example/1":{"values":["8.8.8.8/32"],"updated_at":"2020-01-01"},"a.example/28":{"values":["2001:4860::1/128"],"updated_at":"2020-01-01"}}}
        def resolver(key):
            if key[1]==1: raise OSError("timeout")
            return []
        r=m.resolve_dns(old,{"Example":["a.example"]},resolver)
        self.assertEqual(r["groups"]["Example"],["8.8.8.8/32"])
        self.assertEqual(r["group_dates"]["Example"],"2020-01-01")
        self.assertEqual(r["failures"],["a.example/1"])
    def test_catalog_domain_source(self):
        self.assertIn("chatgpt.com",m.catalog_domains()["ChatGPT / OpenAI"])
if __name__=="__main__": unittest.main()
