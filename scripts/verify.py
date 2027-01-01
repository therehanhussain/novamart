"""Integration checks for the unchanged seed data, with rollback."""

from main import pipeline, DatabaseManager, ROOT, statements
from decimal import Decimal


def verify(cur):
    def query(s):
        cur.execute(s)
        return cur.fetchall()

    def snapshot():
        return query("SELECT * FROM novamart_dw.Fact_Sales ORDER BY sales_key")

    before = snapshot()
    assert pipeline(cur) == (2749, 900, Decimal("2275415.68"))
    assert snapshot() == before
    counts = [
        query("SELECT COUNT(*) FROM novamart_dw." + t)[0][0]
        for t in ["Dim_Customer", "Dim_Product", "Dim_Date", "Dim_Store"]
    ]
    assert counts == [242, 60, 547, 12]
    assert (
        query(
            """SELECT COUNT(*) FROM novamart_dw.Fact_Sales f
 JOIN novamart_dw.Dim_Customer c USING(customer_key)
 JOIN novamart_dw.Dim_Product p USING(product_key)
 JOIN novamart_dw.Dim_Store s USING(store_key)
 JOIN novamart_dw.Dim_Date d USING(date_key)
 JOIN novamart_oltp.Order_Items i ON i.item_id=f.item_id
 JOIN novamart_oltp.Orders o ON o.order_id=i.order_id
 JOIN novamart_oltp.Customers raw ON raw.customer_id=o.customer_id
 WHERE d.full_date=o.order_date AND p.product_id=i.product_id AND s.store_id=o.store_id
 AND (c.customer_id=raw.customer_id OR (c.email=raw.email AND LOWER(c.full_name)=LOWER(TRIM(raw.full_name))))"""
        )[0][0]
        == 2749
    )
    results = []
    for path in sorted((ROOT / "sql").glob("0[34]*")):
        for sql in statements(path):
            cur.execute(sql)
            if cur.with_rows:
                results.append(cur.fetchall())
    assert len(results[0]) == 18 and results[0][0][-1] is None
    assert max(r[-1] for r in results[1]) == 3
    assert sum(r[2] for r in results[2]) == 900
    assert sum(r[1] for r in results[3]) == 900
    cur.execute(
        "UPDATE novamart_oltp.Customers SET city='Test City' WHERE customer_id=1"
    )
    pipeline(cur)
    assert query("SELECT city FROM novamart_dw.Dim_Customer WHERE customer_id=1") == [
        ("Test City",)
    ]
    assert snapshot() == before


if __name__ == "__main__":
    with DatabaseManager().transaction() as cur:
        cur.execute("SAVEPOINT fixture")
        verify(cur)
        cur.execute("ROLLBACK TO SAVEPOINT fixture")
    print("PASS: rerun, surrogate keys, four reports, Type 1 update and reconciliation")
