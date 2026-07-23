import os

class Config:
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "postgresql://catalog_user:catalog_pass@localhost:5432/data_catalog"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Names of tables that the ad-hoc query interface is allowed to read from.
    # This is a hard allowlist -- the query endpoint refuses anything outside it.
    QUERYABLE_TABLES = os.environ.get(
        "QUERYABLE_TABLES",
        "orders,customers,inventory,shipments"
    ).split(",")
    MAX_QUERY_ROWS = int(os.environ.get("MAX_QUERY_ROWS", 500))
