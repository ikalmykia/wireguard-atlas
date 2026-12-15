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
if __name__=="__main__": unittest.main()
