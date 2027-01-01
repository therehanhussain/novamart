from abc import ABC, abstractmethod
import logging, time


class TransformationError(ValueError):
    pass


class BaseETL(ABC):
    def __init__(self, cur):
        self.cur = cur
        self.cleaned = 0

    @abstractmethod
    def extract(self): ...
    @abstractmethod
    def transform(self, rows): ...
    @abstractmethod
    def load(self, rows): ...
    def query(self, sql):
        self.cur.execute(sql)
        return self.cur.fetchall()

    def upsert(self, rows):
        cols = self.columns.split()
        updates = ",".join(f"{c}=incoming.{c}" for c in cols[1:])
        params = ",".join(["%s"] * len(cols))
        sql = f"INSERT INTO novamart_dw.{self.table} ({','.join(cols)}) VALUES ({params}) AS incoming ON DUPLICATE KEY UPDATE {updates}"
        self.cur.executemany(sql, rows)

    def run(self):
        start = time.perf_counter()
        raw = self.extract()
        rows = self.transform(raw)
        result = self.load(rows)
        logging.info(
            "%s extracted=%d cleaned=%d merged=%d loaded=%d seconds=%.3f",
            self.table,
            len(raw),
            self.cleaned,
            len(raw) - len(rows),
            len(rows),
            time.perf_counter() - start,
        )
        return result
