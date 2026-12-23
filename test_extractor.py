import unittest
from decimal import Decimal
from extractor import extract_receipt


class TestExtractor(unittest.TestCase):
    def test_extracts_structured_fields(self):
        sample = "Acme Cloud Lda\nNIF: 501234567\nDate: 2026-12-23\nTOTAL: € 149,90\n"
        rec = extract_receipt(sample)
        self.assertEqual(rec.vendor, "Acme Cloud Lda")
        self.assertEqual(rec.date_iso, "2026-12-23")
        self.assertEqual(rec.currency, "EUR")
        self.assertEqual(rec.total, Decimal("149.90"))
        self.assertEqual(rec.tax_id, "501234567")

    def test_rejects_missing_total(self):
        with self.assertRaises(ValueError):
            extract_receipt("No total here")


if __name__ == "__main__":
    unittest.main()
