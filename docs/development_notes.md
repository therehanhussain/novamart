# Development notes

This document records the design decisions and current limitations of the NovaMart pipeline. Add your own environment details and observations after running the project; do not claim tests or database runs that you have not performed.

## Implementation decisions

- **Fact grain:** Each `Fact_Sales` row represents one source `Order_Items` row, identified by `item_id`. Quantity and net revenue are additive; unit price is not.
- **Surrogate keys:** Warehouse dimensions use generated keys so facts do not depend on operational identifiers.
- **Customer matching:** Customer rows are matched using normalized name and a non-empty normalized email. Missing email values are not treated as reliable identity keys.
- **SCD Type 1:** Customer attributes are overwritten on refresh. This is appropriate when current attributes are required and historical attribute tracking is not in scope.
- **Discount handling:** Negative discounts are converted to zero. Discounts greater than the line's gross value are rejected to prevent negative revenue.
- **Transactions:** Dimension and fact loads run in the transaction managed by `main.py`. MySQL DDL is separate because DDL statements may commit implicitly.

## Validation included

- Unit tests cover deterministic fixture generation, customer identity handling, text normalization, calendar attributes, revenue calculations and invalid discounts.
- `main.py run` compares warehouse line counts, distinct order counts and revenue with the source tables before commit.
- A second reconciliation query checks each source order line against its warehouse fact.
- `scripts/verify.py` checks the original seed fixture, reports and a Type 1 customer update inside a rolled-back verification transaction.

## Record your own development experience

Complete these items only with details you personally observed:

1. Python version, MySQL version and operating system used.
2. First issue encountered, including the actual error message.
3. How you diagnosed it (log entry, SQL query or test).
4. File changed and reason for the change.
5. Command rerun and its actual result.
6. One improvement you would make if the source data were much larger or arrived continuously.

## Scope limitations

- The source data is synthetic and deterministic, not a production retail feed.
- The operational model does not contain inventory movements or stock-on-hand transactions. Reports measure sales, not inventory availability or replenishment.
- The ETL performs a full read of source dimensions and does not propagate hard deletes.
- Customer history uses SCD Type 1, not Type 2.
- The project runs on MySQL and is not a distributed or streaming pipeline.
