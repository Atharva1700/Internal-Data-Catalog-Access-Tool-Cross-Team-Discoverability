-- Core catalog tables. Run this against your Postgres instance before starting the app.

CREATE TABLE IF NOT EXISTS catalog_datasets (
    id SERIAL PRIMARY KEY,
    name VARCHAR(120) UNIQUE NOT NULL,
    table_name VARCHAR(120) NOT NULL,
    description TEXT DEFAULT '',
    owner_team VARCHAR(120) NOT NULL,
    owner_contact VARCHAR(200) DEFAULT '',
    tags VARCHAR(300) DEFAULT '',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_catalog_datasets_owner ON catalog_datasets (owner_team);

CREATE TABLE IF NOT EXISTS catalog_dataset_columns (
    id SERIAL PRIMARY KEY,
    dataset_id INTEGER NOT NULL REFERENCES catalog_datasets(id) ON DELETE CASCADE,
    column_name VARCHAR(120) NOT NULL,
    data_type VARCHAR(60) DEFAULT '',
    description TEXT DEFAULT '',
    is_pii BOOLEAN DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS catalog_access_log (
    id SERIAL PRIMARY KEY,
    dataset_name VARCHAR(120) NOT NULL,
    user_email VARCHAR(200) NOT NULL,
    action VARCHAR(40) NOT NULL,
    detail TEXT DEFAULT '',
    row_count INTEGER,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_access_log_dataset ON catalog_access_log (dataset_name);
CREATE INDEX IF NOT EXISTS idx_access_log_user ON catalog_access_log (user_email);
CREATE INDEX IF NOT EXISTS idx_access_log_created ON catalog_access_log (created_at);

-- Example: minimal seed data (adjust to your real tables)
INSERT INTO catalog_datasets (name, table_name, description, owner_team, owner_contact, tags)
VALUES
  ('orders', 'orders', 'Customer order transactions, one row per order.', 'Commerce', 'commerce-eng@company.com', 'sales,transactions'),
  ('customers', 'customers', 'Customer master records.', 'Growth', 'growth-eng@company.com', 'crm,pii')
ON CONFLICT (name) DO NOTHING;
