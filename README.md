# Internal Data Catalog + Access Tool

A cross-team discoverability tool for internal data. Engineers can search
available datasets by name, owner, or column description instead of asking a
teammate directly. Non-technical stakeholders can run simple, filtered
queries against approved datasets without writing SQL. Every view and query
is recorded in an access log so teams can see who used what, and when.

## Why this exists

Data discovery inside most companies happens over Slack: "hey, does anyone
know which table has shipping status?" This tool replaces that with a
searchable catalog, a safe query surface for non-engineers, and an audit
trail for data owners.

## Architecture

```
data-catalog/
├── backend/            Flask API + Postgres models
│   ├── app.py          App factory / entrypoint
│   ├── models.py       Dataset, DatasetColumn, AccessLog (SQLAlchemy)
│   ├── config.py       DB URL, queryable-table allowlist
│   ├── schema.sql       DDL + example seed rows
│   └── routes/
│       ├── datasets.py    search / view / register datasets
│       ├── query.py       structured (non-SQL) query interface
│       └── access_log.py  who-accessed-what log
└── frontend/           React (Vite) single-page app
    └── src/
        ├── components/SearchPage.jsx      search datasets
        ├── components/DatasetDetail.jsx   column docs + query builder
        ├── components/QueryInterface.jsx  filter builder, no SQL required
        └── components/AccessLogPage.jsx   access history view
```

## Key design decisions

- **No raw SQL from the client, ever.** The query endpoint
  (`POST /api/query/<dataset>`) accepts a small structured filter spec
  (`column`, `op`, `value`) and builds a parameterized query server-side.
  Only tables in `QUERYABLE_TABLES` and columns explicitly documented in the
  catalog can be queried — this is a hard allowlist, not just a UI
  restriction.
- **Every read is logged.** Viewing a dataset's detail page and running a
  query both write a row to `catalog_access_log`, capturing user, dataset,
  action, filters used, and row count returned.
- **Catalog metadata is decoupled from the underlying tables.** Registering
  a dataset (`POST /api/datasets`) just points at an existing table and
  documents its columns — it doesn't touch or copy the source data.

## Local setup

### 1. Database

```bash
createdb data_catalog
psql data_catalog -f backend/schema.sql
```

### 2. Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # edit DATABASE_URL as needed
python app.py          # runs on http://localhost:5000
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev             # runs on http://localhost:5173, proxies /api to :5000
```

## API summary

| Method | Path                          | Purpose                              |
|--------|-------------------------------|---------------------------------------|
| GET    | `/api/datasets?q=&owner=`     | Search datasets                       |
| GET    | `/api/datasets/<name>`        | Dataset detail + column docs          |
| POST   | `/api/datasets`                | Register a new dataset                |
| POST   | `/api/query/<name>`            | Run a structured, filtered query      |
| GET    | `/api/access-log?dataset=&user=` | View access history               |

## Notes / next steps

- `X-User-Email` is currently read from a request header as a stand-in for
  real auth — swap in SSO/JWT verification before using outside a trusted
  internal network.
- Column-level PII flags (`is_pii`) are captured in the schema but not yet
  enforced at query time; a natural next step is to redact or block
  filtering/selection on PII columns for certain roles.
