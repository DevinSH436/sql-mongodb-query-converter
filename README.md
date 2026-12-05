<div align="center">

# SQL ⇄ MongoDB Query Converter

**A lightweight Streamlit tool that translates simple SQL `SELECT` statements into MongoDB query documents, and MongoDB find-style queries back into SQL.**

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-query%20syntax-47A248?logo=mongodb&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-SELECT-4479A1)

</div>

---

## 📌 Overview

Developers moving between relational and document databases often need to rewrite the same query in two dialects. This project parses the core clauses of a SQL `SELECT` (projection, table, `WHERE`, `ORDER BY`, `LIMIT`) and maps them to an equivalent MongoDB filter / projection / sort / limit document, and does the reverse for MongoDB queries supplied as JSON. Both directions run in a single-page Streamlit app.

## ✨ Features

- **Bidirectional conversion** selectable from a radio toggle: SQL → MongoDB and MongoDB → SQL
- **SQL → MongoDB** handles:
  - `SELECT` column lists → projection (`{field: 1}`)
  - `FROM` table → collection name
  - `WHERE` conditions joined by `AND`, with `=`, `!=`, `<>`, `>`, `<`, `>=`, `<=`
  - `ORDER BY` a single column with `ASC` / `DESC`
  - `LIMIT n`
- **MongoDB → SQL** handles `find`, `filter` (implicit equality, `$eq`, `$gt`, `$lt`), `projection`, multi-key `sort` and `limit`
- **Case-insensitive** SQL keyword matching and tolerance for a trailing semicolon
- **Readable output**: generated SQL is syntax-highlighted, MongoDB output is rendered as interactive JSON
- **Inline error reporting** for malformed SQL or invalid JSON

## 🏗️ Architecture

```mermaid
flowchart LR
    U["User"] --> UI["Streamlit UI<br/>main.py"]
    UI -->|"SQL → MongoDB"| S2M["converter/sql_to_mongo.py<br/>regex clause parser"]
    UI -->|"MongoDB → SQL"| J["json.loads"]
    J --> M2S["converter/mongo_to_sql.py<br/>clause builder"]
    S2M --> OJ["st.json<br/>Mongo query document"]
    M2S --> OS["st.code<br/>SQL string"]
    OJ --> UI
    OS --> UI
```

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3 |
| UI | Streamlit |
| Parsing | Python `re` (regular expressions), `json` |
| Target dialects | SQL `SELECT`, MongoDB `find` query documents |

## 📁 Project Structure

```text
sql-mongodb-query-converter/
├── main.py                  # Streamlit app: direction toggle, input boxes, rendering
└── converter/
    ├── sql_to_mongo.py      # sql_to_mongo(sql: str) -> dict
    └── mongo_to_sql.py      # mongo_to_sql(query: dict) -> str
```

## 🚀 Getting Started

### Prerequisites

- Python 3
- pip

### Installation

```bash
git clone https://github.com/DevinSH436/sql-mongodb-query-converter.git
cd sql-mongodb-query-converter
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install streamlit
```

No environment variables or database connection are required; the tool only transforms query text.

### Run

```bash
streamlit run main.py
```

Streamlit prints a local URL (by default `http://localhost:8501`). Choose a direction, paste a query, and click **Convert**.

The converters can also be used directly from Python:

```python
from converter.sql_to_mongo import sql_to_mongo
from converter.mongo_to_sql import mongo_to_sql
```

## 🔬 How It Works

### SQL → MongoDB

`sql_to_mongo` strips the trailing `;` and extracts each clause with a case-insensitive regular expression:

| SQL clause | Extraction | MongoDB output key |
|---|---|---|
| `SELECT a, b` | text between `SELECT` and `FROM`, split on commas | `projection: {"a": 1, "b": 1}` |
| `FROM t` | first identifier after `FROM` | `collection: "t"` |
| `WHERE ...` | text up to `ORDER BY` / `LIMIT` / end, split on `AND` | `filter` |
| `ORDER BY c DESC` | column + optional direction | `sort: [["c", -1]]` |
| `LIMIT n` | integer | `limit: n` |

Each `WHERE` condition is matched as `field operator value` and mapped to a MongoDB operator:

| SQL | MongoDB |
|---|---|
| `=` | `{field: value}` |
| `!=`, `<>` | `{"$ne": value}` |
| `>` / `<` | `{"$gt": value}` / `{"$lt": value}` |
| `>=` / `<=` | `{"$gte": value}` / `{"$lte": value}` |

Numeric literals are converted to numbers; quoted strings have their quotes removed.

**Example**

```sql
SELECT name, age FROM users WHERE age >= 18 AND city = 'Paris' ORDER BY age DESC LIMIT 10
```

```json
{
  "collection": "users",
  "filter": { "age": { "$gte": 18 }, "city": "Paris" },
  "projection": { "name": 1, "age": 1 },
  "sort": [["age", -1]],
  "limit": 10
}
```

### MongoDB → SQL

`mongo_to_sql` expects a JSON object with a `find` key naming the collection, plus optional `filter`, `projection`, `sort` and `limit`. Projected fields with value `1` become the column list (otherwise `SELECT *`), filter entries become `AND`-joined predicates, and sort directions `1` / `-1` become `ASC` / `DESC`.

**Example**

```json
{
  "find": "users",
  "filter": { "age": { "$gt": 18 }, "status": "active" },
  "projection": { "name": 1, "age": 1 },
  "sort": { "age": -1 },
  "limit": 5
}
```

```sql
SELECT name, age FROM users WHERE age > 18 AND status = active ORDER BY age DESC LIMIT 5;
```

### Current limitations

- Only `AND` is supported in `WHERE`; `OR`, `IN`, `LIKE`, `BETWEEN`, `IS NULL`, joins, `GROUP BY` and aggregates are not parsed
- `SELECT *` is emitted as a projection on a field literally named `*`
- MongoDB → SQL does not quote string values and ignores operators other than `$eq`, `$gt` and `$lt`
- The two directions use different keys for the collection (`collection` vs `find`), so output is not directly round-trippable

## 🗺️ Roadmap

- Replace regex parsing with a SQL parser such as `sqlglot` to support `OR`, `IN`, `LIKE`, `BETWEEN` and nested conditions
- Translate `GROUP BY` and aggregate functions into MongoDB aggregation pipelines (`$match`, `$group`, `$sort`, `$limit`)
- Safely parse literals (e.g. `ast.literal_eval`) and quote strings correctly in generated SQL
- Add a `requirements.txt` and a pytest suite covering both conversion directions

## 👤 Author

**Devin Shiv** · M.Sc. Computer Science (AI/ML)
GitHub: [@DevinSH436](https://github.com/DevinSH436)
