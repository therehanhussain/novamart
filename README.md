# NovaMart | Retail sales warehouse

Turn 18 months of simulated retail orders into four reproducible sales reports. The assignment defines a sales fact and six operational tables. There is no stock ledger, so these reports measure units sold, not stock on hand or replenishment needs.

## Start on Windows

Install Python 3.12 and MySQL Community Server 8.4. Start the MySQL service. Workbench is useful for inspecting the results. Use an isolated training server with empty or absent novamart_oltp and novamart_dw schemas. Your account needs CREATE, REFERENCES, SELECT, INSERT and UPDATE on both schemas. No database is dropped by the scripts.

Extract the ZIP. Open the folder containing main.py in VS Code, then open a PowerShell terminal there. If you want the included commit history, first follow the Git section below instead of opening the extracted source directly.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
~~~

Enter your local MySQL username and password, check host and port, save and close. Quote values containing spaces or #. Never commit .env. Run these commands from the same folder.

~~~powershell
.\.venv\Scripts\python.exe main.py all
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe -m scripts.verify
~~~

On Linux or macOS use python3.12 -m venv .venv, source .venv/bin/activate, pip install -r requirements.txt, copy .env.example to .env and edit it. Use python in place of the Windows interpreter path above.

**Use all only on first setup.** It creates schemas, generates data, runs ETL and overwrites the four report CSVs. Later use the following commands with the same interpreter.

| Command | Purpose |
|---|---|
| python main.py setup | Create schemas and seed once without running ETL |
| python main.py run | Refresh the warehouse from existing source data |
| python main.py reports | Refresh the CSVs from the warehouse |
| python -m scripts.verify | Verify the original fixture, including a temporary Type 1 update rolled back at the end |

For manual setup, run sql/01_oltp_schema.sql and sql/02_dw_schema.sql in Workbench, then python scripts/generate_data.py, python main.py run and python main.py reports. Use one setup method. Refresh the Schemas pane. Open sql/04_validation.sql to check quality and sql/03_analytics_queries.sql to view all four results.

If setup reports populated tables, use run. If access is denied, check credentials and schema grants. A refused connection usually means the server is stopped or the port differs. A missing module usually indicates a different Python interpreter. Examine logs/pipeline.log for details. DDL commits separately in MySQL. The seed and warehouse refresh each have their own transaction.

## Architecture

~~~mermaid
flowchart TD
 A[Seeded Faker data] --> B[MySQL OLTP]
 B --> C[Python dimension jobs]
 C --> D[Surrogate key maps]
 B --> E[Order lines]
 D --> F[SalesETL]
 E --> F
 F --> G[Reconcile before commit]
 G --> H[MySQL warehouse]
 H --> I[SQL reports and CSVs]
~~~

![Operational relationships](docs/oltp_eer_diagram.png)

Each child references one parent. A parent may have zero or many children. Order_Items resolves the many-to-many relationship between products and orders. Its unit price is the price at purchase. Products.price is the catalog price. Source email is nullable and nonunique, and source discounts can be negative for the exercise.

![Warehouse](docs/dw_star_schema.png)

Each fact represents one source item_id. Sum quantity and net revenue. Unit price is nonadditive. Order ID supports distinct order counts. Department and category are stored together for reporting. The calendar includes every day between the first and last order, including leap day. All four dimension keys are indexed in Fact_Sales.

These PNGs are SQL-derived Graphviz diagrams. For the required native Workbench documentation, use Database → Reverse Engineer on each schema separately, select all its tables, place them on an EER diagram and arrange the relationships. Save each model as .mwb. Use File → Export → Export as PNG to replace the corresponding PNG in docs. To demonstrate forward engineering, use Database → Forward Engineer on a separate empty training instance and compare the constraints with the SQL scripts.

## Cleaning and validation

Seed 42 creates 6 categories, 12 stores, 60 products, 250 customer rows and 900 orders from January 2024 through June 2025. 25 customer names and 6 product names have whitespace and casing errors. The ETL normalizes names and replaces 20 missing emails with unknown@novamart.local. Missing emails never establish identity. Matching normalized names and nonempty emails resolve to the lowest source ID, preserving all sales for the eight aliases.

Type 1 overwrites customer attributes including city and loyalty tier. Prior values are not retained. This full read with upserts assumes stable identities and no hard deletes. Changed identity groups require remapping and dimension cleanup. Each line uses exact decimal arithmetic. Negative discounts become zero. A discount above gross sales aborts the warehouse transaction. Loaded counts include unchanged upserts. The integration test checks the original seed, so run it before editing source data.

| Seed result | Expected |
|---|---:|
| Customer dimension | 242 |
| Calendar days | 547 |
| Corrected discounts | 55 |
| Fact rows | 2,749 |
| Revenue in USD | 2,275,415.68 |

See [successful execution log](docs/sample_execution.log). The reports directory contains actual sample exports.

* monthly.csv includes zero-sales months. Growth is blank for the first month or after a zero base.
* regional.csv ranks by units and keeps ties. Three ranks may include more than three products.
* customers.csv contains 237 customers with orders. Gold starts at $10,000 and Silver at $4,000. These are configurable business assumptions independent of loyalty.
* day_type.csv shows 644 weekday and 256 weekend orders. Average order value was $2,551.80 and $2,468.97 respectively. Compare per-day volume before making staffing decisions because the periods have different numbers of days.

## Development notes and validation

Design choices, validation behavior and known limitations are documented in [docs/development_notes.md](docs/development_notes.md). Complete its development-experience prompts with your own observations after running the project.

The unit tests cover deterministic data generation, customer identity handling, text normalization, calendar attributes, revenue calculations and invalid discounts. Run them with:

~~~powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
~~~

The database-backed verification requires the MySQL schemas and seed data to have been created first:

~~~powershell
.\.venv\Scripts\python.exe -m scripts.verify
~~~

## Git and submission

The ZIP includes a local Git bundle alongside the source directory. For a new working copy with commit history run the following from the extraction directory.

~~~powershell
git clone novamart.bundle NovaMartWork
cd NovaMartWork
git remote rename origin bundle
git remote add origin YOUR_GITHUB_REPOSITORY_URL
~~~

Use a GitHub repository initialized with a README on main. Protect main and develop with required pull requests, requiring a peer approval for teams. Create develop from main on GitHub before integration. To apply the packaged commits to a new, otherwise empty repository, use Git Bash and review any README conflict before continuing.

~~~bash
git fetch origin
git switch -c develop --track origin/develop
git switch -c feature/retail-pipeline
git cherry-pick $(git rev-list --reverse bundle/feature/novamart)
git push -u origin feature/retail-pipeline
~~~

If README conflicts, combine the contents, git add README.md and git cherry-pick --continue. Open a PR into develop, attach the checks and request review. Use separate feature branches for Workbench exports and further changes. Merge develop into main through a reviewed PR. Verify a fresh clone of main with the setup commands. Submit the repository URL and docs/sample_execution.log. The bundled local commits do not document GitHub reviews or merges.
