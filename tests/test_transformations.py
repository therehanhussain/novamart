import unittest
from datetime import date
from decimal import Decimal

import pandas as pd

from src.base_etl import BaseETL, TransformationError
from src.dimension_etl import DateETL, ProductETL, StoreETL, CustomerETL
from src.fact_etl import SalesETL


class DimensionTransformationTests(unittest.TestCase):
    def test_date_dimension_builds_calendar_attributes(self):
        etl = DateETL(None)
        rows = etl.transform(pd.to_datetime([date(2024, 2, 29), date(2024, 3, 2)]))
        self.assertEqual(rows[0], (20240229, date(2024, 2, 29), 29, 2, 1, 2024, 0))
        self.assertEqual(rows[1][-1], 1)

    def test_product_dimension_normalizes_text(self):
        etl = ProductETL(None)
        rows = etl.transform([(7, "  wireless   MOUSE ", "electronics", "technology", Decimal("25.00"))])
        self.assertEqual(rows[0][1:4], ("Wireless Mouse", "Electronics", "Technology"))

    def test_store_dimension_normalizes_text(self):
        etl = StoreETL(None)
        rows = etl.transform([(2, " new   york ", "north", " jane doe ", "flagship")])
        self.assertEqual(rows[0], (2, "New York", "North", "Jane Doe", "Flagship"))

    def test_customer_missing_emails_do_not_merge_people(self):
        etl = CustomerETL(None)
        rows = [(1, " Alex Kim ", None, "Boston", "Gold", date(2023, 1, 1)),
                (2, "Alex Kim", None, "Boston", "Gold", date(2023, 1, 1))]
        cleaned = etl.transform(rows)
        self.assertEqual(len(cleaned), 2)
        self.assertEqual(etl.aliases, {1: 1, 2: 2})

    def test_customer_duplicate_identity_maps_to_first_source_id(self):
        etl = CustomerETL(None)
        rows = [(1, " Alex Kim ", "ALEX@example.com", "Boston", "Gold", date(2023, 1, 1)),
                (2, "Alex Kim", "alex@example.com", "Boston", "Gold", date(2023, 1, 1))]
        cleaned = etl.transform(rows)
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(etl.aliases, {1: 1, 2: 1})


class FactTransformationTests(unittest.TestCase):
    def setUp(self):
        self.etl = SalesETL(None, *[{1: 101} for _ in range(4)])

    def test_zero_discount_is_preserved(self):
        row = (1, 10, 1, 1, 1, 1, 2, Decimal("12.50"), Decimal("0.00"))
        self.assertEqual(self.etl.transform([row])[0][-1], Decimal("25.00"))

    def test_discount_equal_to_gross_produces_zero_revenue(self):
        row = (1, 10, 1, 1, 1, 1, 2, Decimal("12.50"), Decimal("25.00"))
        self.assertEqual(self.etl.transform([row])[0][-1], Decimal("0.00"))

    def test_discount_above_gross_is_rejected(self):
        row = (1, 10, 1, 1, 1, 1, 2, Decimal("12.50"), Decimal("25.01"))
        with self.assertRaises(TransformationError):
            self.etl.transform([row])


class ETLContractTests(unittest.TestCase):
    def test_base_etl_is_abstract(self):
        with self.assertRaises(TypeError):
            BaseETL(None)

    def test_base_run_returns_load_result(self):
        class ExampleETL(BaseETL):
            table = "Example"
            def extract(self): return [1, 2]
            def transform(self, rows): return [value * 2 for value in rows]
            def load(self, rows): return len(rows)

        self.assertEqual(ExampleETL(None).run(), 2)


if __name__ == "__main__":
    unittest.main()
