import argparse, logging, time, csv
from src.db_manager import ROOT, DatabaseManager, statements
from src.dimension_etl import DateETL, CustomerETL, ProductETL, StoreETL
from src.fact_etl import SalesETL
from scripts.generate_data import seed


def pipeline(cur):
    maps = [job(cur).run() for job in (DateETL, CustomerETL, ProductETL, StoreETL)]
    SalesETL(cur, *maps).run()
    cur.execute(
        """SELECT COUNT(*),COUNT(DISTINCT order_id),SUM(total_revenue) FROM novamart_dw.Fact_Sales"""
    )
    actual = cur.fetchone()
    cur.execute(
        """SELECT COUNT(*),COUNT(DISTINCT order_id),SUM(quantity*unit_price-GREATEST(discount_amount,0)) FROM novamart_oltp.Order_Items"""
    )
    if actual != cur.fetchone():
        raise RuntimeError("Source and warehouse totals differ")
    cur.execute(
        """SELECT COUNT(*) FROM novamart_oltp.Order_Items i LEFT JOIN novamart_dw.Fact_Sales f USING(item_id)
 WHERE f.item_id IS NULL OR f.order_id<>i.order_id OR f.total_revenue<>i.quantity*i.unit_price-GREATEST(i.discount_amount,0)"""
    )
    if cur.fetchone()[0]:
        raise RuntimeError("Line reconciliation failed")
    logging.info("Reconciled lines=%s orders=%s revenue_usd=%s", *actual)
    return actual


def reports(cur):
    folder = ROOT / "reports"
    folder.mkdir(exist_ok=True)
    names = iter(["monthly", "regional", "customers", "day_type"])
    for sql in statements(ROOT / "sql/03_analytics_queries.sql"):
        cur.execute(sql)
        if cur.with_rows:
            path = folder / (next(names) + ".csv")
            with path.open("w", newline="", encoding="utf-8") as out:
                writer = csv.writer(out)
                writer.writerow(cur.column_names)
                writer.writerows(cur.fetchall())
            print(path.name)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["setup", "run", "reports", "all"])
    task = parser.parse_args().command
    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(ROOT / "logs/pipeline.log"),
        ],
    )
    start = time.perf_counter()
    try:
        db = DatabaseManager()
        if task in ("all", "setup"):
            with db.transaction() as cur:
                for path in sorted((ROOT / "sql").glob("0[12]*.sql")):
                    for statement in statements(path):
                        cur.execute(statement)
                seed(cur)
        if task in ("all", "run"):
            with db.transaction() as cur:
                pipeline(cur)
        if task in ("all", "reports"):
            with db.transaction() as cur:
                reports(cur)
        logging.info(
            "%s SUCCESS errors=0 seconds=%.3f", task, time.perf_counter() - start
        )
    except Exception:
        logging.exception("%s FAILED seconds=%.3f", task, time.perf_counter() - start)
        raise


if __name__ == "__main__":
    main()
