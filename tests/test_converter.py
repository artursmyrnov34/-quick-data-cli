import json
import tempfile
import unittest
from pathlib import Path

from converter import csv_to_json, json_to_csv


class TestConverter(unittest.TestCase):
    def test_csv_to_json_with_delimiter_and_columns(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            csv_file = tmp / "sample.csv"
            json_file = tmp / "out.json"
            csv_file.write_text("id;name;role\n1;Artur;Admin\n2;Zain;User\n", encoding="utf-8")

            count = csv_to_json(
                csv_file, json_file, delimiter=";", columns=["id", "name"], limit=1
            )
            self.assertEqual(count, 1)
            result = json.loads(json_file.read_text(encoding="utf-8"))
            self.assertEqual(result, [{"id": "1", "name": "Artur"}])

    def test_json_to_csv(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            json_file = tmp / "sample.json"
            csv_file = tmp / "out.csv"
            json_file.write_text(
                json.dumps([{"city": "Calgary", "country": "Canada"}]),
                encoding="utf-8",
            )

            count = json_to_csv(json_file, csv_file)
            self.assertEqual(count, 1)
            content = csv_file.read_text(encoding="utf-8")
            self.assertIn("city,country", content)
            self.assertIn("Calgary,Canada", content)


if __name__ == "__main__":
    unittest.main()
