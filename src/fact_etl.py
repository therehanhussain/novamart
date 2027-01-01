from decimal import Decimal
from .base_etl import BaseETL, TransformationError


class SalesETL(BaseETL):
    table = "Fact_Sales"
    columns = "item_id order_id date_key customer_key product_key store_key quantity_sold unit_price discount_amount total_revenue"

    def __init__(self, cur, dates, customers, products, stores):
        super().__init__(cur)
        self.maps = dates, customers, products, stores

    def extract(self):
        return self.query(
            """SELECT item_id,order_id,order_date,customer_id,product_id,store_id,quantity,unit_price,discount_amount
  FROM novamart_oltp.Order_Items JOIN novamart_oltp.Orders USING(order_id)"""
        )

    def transform(self, rows):
        result = []
        for item, order, *ids, qty, price, discount in rows:
            try:
                keys = [m[i] for m, i in zip(self.maps, ids, strict=True)]
            except KeyError as exc:
                raise TransformationError(f"Missing dimension for line {item}") from exc
            if discount < 0:
                discount = Decimal("0.00")
                self.cleaned += 1
            revenue = qty * price - discount
            if revenue < 0:
                raise TransformationError(f"Excess discount on line {item}")
            result.append((item, order, *keys, qty, price, discount, revenue))
        return result

    def load(self, rows):
        self.upsert(rows)
