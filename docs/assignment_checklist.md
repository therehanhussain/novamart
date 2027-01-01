# Assignment requirement checklist

This checklist maps the Greenfield NovaMart brief to the files in this repository. A checked item means the relevant implementation is present in the code; it does not replace a live database demonstration or required Workbench export.

## Phase 1 — OLTP database and ER model (15%)

- [x] Six operational tables: Categories, Stores, Products, Customers, Orders and Order_Items.
- [x] Primary keys, foreign keys, NOT NULL, UNIQUE, ENUM and CHECK constraints where appropriate.
- [x] Relational structure separates categories, products, stores, customers, orders and order lines.
- [x] SQL schema in `sql/01_oltp_schema.sql`.
- [ ] Reverse-engineer the schema in MySQL Workbench, save the native `.mwb` model and export a fresh Workbench EER PNG. The current PNG is a SQL-derived diagram, not a native Workbench model.
- [x] Deterministic seed data meets the brief's recommended volume: 6 categories, 12 stores, 60 products, 250 customer rows, 900 orders and 2,749 order lines.

## Phase 2 — Dimensional warehouse (20%)

- [x] Star schema in `sql/02_dw_schema.sql`.
- [x] Fact table at order-item grain with surrogate foreign keys and sales measures.
- [x] Date, customer, product and store dimensions.
- [x] Product category and department are denormalized into the product dimension.
- [x] Customer dimension uses SCD Type 1 overwrite behavior.
- [x] Foreign-key indexes are defined on the fact table.
- [ ] Reverse-engineer and save a native Workbench `.mwb` model and export a fresh Workbench Star Schema PNG.

## Phase 3 — Python OOP ETL (30%)

- [x] Abstract `BaseETL` with `extract`, `transform` and `load` methods.
- [x] Concrete customer, product, store, date and sales ETL classes.
- [x] `DatabaseManager` encapsulates credentials, connection pooling and transactions.
- [x] Credentials are read from `.env`; `.env` is ignored by Git.
- [x] Cleansing covers missing emails, text normalization, duplicate customer identities and negative discounts.
- [x] Missing dimension mappings and invalid revenue raise a transformation exception.
- [x] Execution metrics and failures are logged.
- [x] Unit tests cover deterministic data generation and core transformation rules.

## Phase 4 — Analytical SQL (20%)

- [x] Monthly revenue and month-over-month growth using window functions.
- [x] Top product ranks by region and category using CTEs and `DENSE_RANK`.
- [x] Customer spending tiers using conditional aggregation and `CASE`.
- [x] Weekend versus weekday order volume, units sold and average order value.
- [x] CSV exports are stored in `reports/`.

## Phase 5 — Git and GitHub workflow (15%)

- [x] Local Git bundle contains the original feature branch history.
- [x] `.gitignore`, `.env.example`, pinned requirements and pull-request template are included.
- [ ] Import the updated working tree into your GitHub repository and commit the changes using your own Git identity.
- [ ] Create feature branches and submit pull requests into `develop`.
- [ ] Obtain a genuine peer review/approval where team review is required.
- [ ] Merge through a reviewed PR and verify a fresh clone of `main`.
- [ ] Include the repository URL and a fresh successful execution log in the submission.

## Final local verification

1. Create the schemas and seed the database using `python main.py all` on a clean training database.
2. Run `python -m unittest discover -s tests -v`.
3. Run `python -m scripts.verify` against the original seed fixture.
4. Run `python main.py run` and `python main.py reports` after the initial setup.
5. Capture genuine MySQL Workbench screenshots and save the native `.mwb` models.
6. Update `docs/development_notes.md` with your actual environment, issues and observations.
