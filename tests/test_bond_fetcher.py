import csv
import tempfile
import unittest
from pathlib import Path

from python_test.bond_fetcher import CSV_COLUMNS, convert_row, save_csv


class BondFetcherTests(unittest.TestCase):
    def test_convert_row_maps_api_fields_to_required_columns(self):
        raw = {
            "isin": "CND10007C4N2",
            "bondCode": "239983",
            "entyFullName": "Ministry of Finance of the People's Republic of China",
            "bondType": "Treasury Bond",
            "issueStartDate": "2023-12-22",
            "debtRtng": "---",
        }

        self.assertEqual(
            convert_row(raw),
            {
                "ISIN": "CND10007C4N2",
                "Bond Code": "239983",
                "Issuer": "Ministry of Finance of the People's Republic of China",
                "Bond Type": "Treasury Bond",
                "Issue Date": "2023-12-22",
                "Latest Rating": "---",
            },
        )

    def test_save_csv_writes_required_header_and_rows(self):
        rows = [{
            "ISIN": "CND10007C4N2",
            "Bond Code": "239983",
            "Issuer": "Ministry of Finance of the People's Republic of China",
            "Bond Type": "Treasury Bond",
            "Issue Date": "2023-12-22",
            "Latest Rating": "---",
        }]

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "treasury_bond_2023.csv"
            save_csv(rows, out)
            with out.open("r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                self.assertEqual(reader.fieldnames, CSV_COLUMNS)
                self.assertEqual(list(reader), rows)


if __name__ == "__main__":
    unittest.main()
