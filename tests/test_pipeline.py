from unittest import TestCase
from decimal import Decimal
from scripts.generate_data import generate
from src.dimension_etl import CustomerETL
from src.fact_etl import SalesETL, TransformationError


class Tests(TestCase):
    def test_repeatable(self):
        data = generate()
        self.assertEqual(data, generate())
        self.assertEqual(len(data["Orders"]), 900)
        self.assertEqual(sum(r[-1] < 0 for r in data["Order_Items"]), 55)

    def test_dedup(self):
        etl = CustomerETL(None)
        rows = etl.transform(generate()["Customers"])
        self.assertEqual(len(rows), 242)
        self.assertEqual(len(etl.aliases), 250)
        self.assertEqual(sum(r[2] == "unknown@novamart.local" for r in rows), 20)

    def test_missing_email_not_identity(self):
        rows = [(i, "  ann lee ", None, "boston", "gold", None) for i in (1, 2)]
        result = CustomerETL(None).transform(rows)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0][1], "Ann Lee")

    def setUp(self):
        self.etl = SalesETL(None, *[{1: i} for i in range(4)])
        self.row = (1, 2, 1, 1, 1, 1, 3, Decimal("3.30"))

    def test_discount_once(self):
        self.assertEqual(self.etl.transform([(*self.row, 1)])[0][-1], Decimal("8.90"))

    def test_negative(self):
        self.assertEqual(self.etl.transform([(*self.row, -2)])[0][-1], Decimal("9.90"))

    def test_invalid(self):
        with self.assertRaises(TransformationError):
            self.etl.transform([(*self.row, 11)])

    def test_missing_key(self):
        with self.assertRaises(TransformationError):
            self.etl.transform([(1, 2, 9, 1, 1, 1, 3, 2, 0)])
