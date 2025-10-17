# Data Engineering Assessment

Welcome!  
This exercise evaluates your core **data-engineering** skills:

| Competency | Focus                                                         |
| ---------- | ------------------------------------------------------------- |
| SQL        | relational modelling, normalisation, DDL/DML scripting        |
| Python ETL | data ingestion, cleaning, transformation, & loading (ELT/ETL) |

---

## 0 Prerequisites & Setup

> **Allowed technologies**

- **Python ≥ 3.8** – all ETL / data-processing code
- **MySQL 8** – the target relational database
- **Lightweight helper libraries only** (e.g. `pandas`, `mysql-connector-python`).  
  List every dependency in **`requirements.txt`** and justify anything unusual.
- **No ORMs / auto-migration tools** – write plain SQL by hand.

---

## 1 Clone the skeleton repo

```
git clone https://github.com/100x-Home-LLC/data_engineer_assessment.git
```

✏️ Note: Rename the repo after cloning and add your full name.

**Start the MySQL database in Docker:**

```
docker-compose -f docker-compose.initial.yml up --build -d
```

- Database is available on `localhost:3306`
- Credentials/configuration are in the Docker Compose file
- **Do not change** database name or credentials

For MySQL Docker image reference:
[MySQL Docker Hub](https://hub.docker.com/_/mysql)

---

### Problem

- You are provided with a raw JSON file containing property records is located in data/
- Each row relates to a property. Each row mixes many unrelated attributes (property details, HOA data, rehab estimates, valuations, etc.).
- There are multiple Columns related to this property.
- The database is not normalized and lacks relational structure.
- Use the supplied Field Config.xlsx (in data/) to understand business semantics.

### Task

- **Normalize the data:**

  - Develop a Python ETL script to read, clean, transform, and load data into your normalized MySQL tables.
  - Refer the field config document for the relation of business logic
  - Use primary keys and foreign keys to properly capture relationships

- **Deliverable:**
  - Write necessary python and sql scripts
  - Place your scripts in `sql/` and `scripts/`
  - The scripts should take the initial json to your final, normalized schema when executed
  - Clearly document how to run your script, dependencies, and how it integrates with your database.

**Tech Stack:**

- Python (include a `requirements.txt`)
  Use **MySQL** and SQL for all database work
- You may use any CLI or GUI for development, but the final changes must be submitted as python/ SQL scripts
- **Do not** use ORM migrations—write all SQL by hand

---

## Submission Guidelines

- Edit the section to the bottom of this README with your solutions and instructions for each section at the bottom.
- Place all scripts/code in their respective folders (`sql/`, `scripts/`, etc.)
- Ensure all steps are fully **reproducible** using your documentation
- Create a new private repo and invite the reviewer https://github.com/mantreshjain

---

**Good luck! We look forward to your submission.**

## Solutions and Instructions (Filed by Candidate)

**Document your database design and solution here:**

- Explain your schema and any design decisions
- Give clear instructions on how to run and test your script

Schema design
-------------

I normalized the JSON into these logical tables (see `sql/ddl.sql`):

- `markets` — reference table for market names.
- `sources` — reference table for data sources (e.g., Auction.com, Internal).
- `reviewers` — reference table for final reviewer names.
- `properties` — main table with one row per property containing core scalar attributes and FKs to the reference tables.
- `valuations` — one-to-many child table capturing each valuation object in the JSON.
- `hoas` — one-to-many child table for HOA entries.
- `rehabs` — one-to-many child table for rehab estimates and flags.

Design notes:

- I used VARCHAR/text types for freeform text and DECIMAL for monetary values to avoid floating point issues.
- Geographic coordinates are stored as DECIMAL with sufficient precision.
- Parent/child relationships use foreign keys with ON DELETE CASCADE for child tables so removing a property removes related child rows.

How to run (quick)
------------------

1. Start the MySQL Docker container (from repository root):

```powershell
docker-compose -f docker-compose.initial.yml up --build -d
```

2. Install Python dependencies in a venv and run the ETL:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt
python scripts\etl.py
```

3. Validate that rows were loaded (connect to MySQL on localhost:3306 using credentials from `docker-compose.initial.yml`) and run the queries in `sql/validate.sql`.

ETL logic
---------

- The ETL script `scripts/etl.py` performs the following steps:
  1. Applies the DDL in `sql/ddl.sql` to create the normalized schema.
  2. Iterates the JSON file `data/fake_property_data_new.json`.
  3. For each property object, it upserts reference values (market, source, final reviewer) into their tables.
  4. Inserts the property into `properties` with normalized scalar fields. Uses helper functions to coerce integers and decimals, and to normalize values like `Rent_Restricted`.
  5. Inserts any child arrays (`Valuation`, `HOA`, `Rehab`) into the corresponding child tables.

Edge cases handled:

- Nulls and empty strings are normalized to SQL NULLs.
- Numeric values stored as strings (e.g., "5649 sqft") are parsed to extract the integer portion.
- Monetary and ratio values are coerced to Decimal to avoid float rounding.

Files added
-----------

- `sql/ddl.sql` — CREATE TABLE statements for normalized schema.
- `sql/validate.sql` — basic validation queries.
- `scripts/etl.py` — main ETL script that loads the JSON into MySQL.
- `requirements.txt` — Python dependencies.

Validation
----------

After running the ETL, run `sql/validate.sql` in your MySQL client to confirm counts and sample joins. Example quick check using the command-line mysql client:

```powershell
docker exec -it mysql_ctn mysql -u db_user -p6equj5_db_user home_db -e "source /var/lib/mysql/ddl.sql; SELECT COUNT(*) FROM properties;"
```

Notes & next steps
------------------

- The script focuses on correctness and readability. For very large input files you may want to batch inserts or use LOAD DATA INFILE for performance.
- I included `pandas` in `requirements.txt` as an optional helpful library for more complex transformations; the current script doesn't require pandas but it's common in ETL workloads.
- If you'd like, I can add a more robust CLI, logging, or unit tests for the parsing helpers.

**Document your ETL logic here:**

- Outline your approach and design
- Provide instructions and code snippets for running the ETL
- List any requirements
