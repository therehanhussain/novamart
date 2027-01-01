import pandas as pd
from .base_etl import BaseETL, TransformationError


def clean(s):
    return " ".join(s.split()).title()


class DimensionETL(BaseETL):
    def extract(self):
        return self.query(self.sql)

    def load(self, rows):
        self.upsert(rows)
        return dict(
            self.query(
                f"SELECT {self.natural},{self.key} FROM novamart_dw.{self.table}"
            )
        )


class CustomerETL(DimensionETL):
    table = "Dim_Customer"
    natural, key = "customer_id", "customer_key"
    columns = "customer_id full_name email city loyalty_tier signup_date"
    sql = "SELECT customer_id,full_name,email,city,loyalty_tier,signup_date FROM novamart_oltp.Customers ORDER BY customer_id"

    def transform(self, rows):
        self.aliases = {}
        seen = {}
        result = []
        for row in rows:
            i, name, email, city, tier, signup = row
            name = clean(name)
            email = (email or "").strip().lower()
            identity = (name, email) if email else (i,)
            canonical = seen.setdefault(identity, i)
            self.aliases[i] = canonical
            out = (
                i,
                name,
                email or "unknown@novamart.local",
                clean(city),
                clean(tier),
                signup,
            )
            self.cleaned += out != row
            if i == canonical:
                result.append(out)
        return result

    def load(self, rows):
        keys = super().load(rows)
        return {i: keys[c] for i, c in self.aliases.items()}


class ProductETL(DimensionETL):
    table = "Dim_Product"
    natural, key = "product_id", "product_key"
    columns = "product_id product_name category_name department price"
    sql = "SELECT product_id,product_name,category_name,department,price FROM novamart_oltp.Products JOIN novamart_oltp.Categories USING(category_id)"

    def transform(self, rows):
        result = [(i, clean(n), clean(c), clean(d), p) for i, n, c, d, p in rows]
        self.cleaned = sum(a != b for a, b in zip(result, rows))
        return result


class StoreETL(DimensionETL):
    table = "Dim_Store"
    natural, key = "store_id", "store_key"
    columns = "store_id city region manager store_type"
    sql = "SELECT store_id,city,region,manager,store_type FROM novamart_oltp.Stores"

    def transform(self, rows):
        result = [(i, *map(clean, fields)) for i, *fields in rows]
        self.cleaned = sum(a != b for a, b in zip(result, rows))
        return result


class DateETL(DimensionETL):
    table = "Dim_Date"
    natural, key = "full_date", "date_key"
    columns = "date_key full_date day month quarter year is_weekend"

    def extract(self):
        first, last = self.query(
            "SELECT MIN(order_date),MAX(order_date) FROM novamart_oltp.Orders"
        )[0]
        if first is None:
            raise TransformationError("No orders. Run setup first.")
        return pd.date_range(first, last)

    def transform(self, rows):
        return [
            (
                int(d.strftime("%Y%m%d")),
                d.date(),
                d.day,
                d.month,
                d.quarter,
                d.year,
                int(d.weekday() >= 5),
            )
            for d in rows
        ]
