from flask import Blueprint, request, jsonify, current_app
from sqlalchemy import text
from models import db, Dataset, AccessLog

query_bp = Blueprint("query", __name__)

ALLOWED_OPERATORS = {"=", "!=", ">", "<", ">=", "<=", "like"}


def _requesting_user():
    return request.headers.get("X-User-Email", "anonymous@unknown")


@query_bp.route("/api/query/<string:dataset_name>", methods=["POST"])
def run_query(dataset_name):
    """A safe, no-SQL query interface for non-technical users.

    This deliberately does NOT accept raw SQL. Instead it accepts a small
    structured filter spec and builds a parameterized, allowlisted query:

    {
      "columns": ["order_id", "status"],       # optional, defaults to all documented columns
      "filters": [{"column": "status", "op": "=", "value": "shipped"}],
      "limit": 100
    }
    """
    dataset = Dataset.query.filter_by(name=dataset_name).first()
    if not dataset:
        return jsonify({"error": "Unknown dataset"}), 404

    if dataset.table_name not in current_app.config["QUERYABLE_TABLES"]:
        return jsonify({"error": "This dataset is not enabled for the query interface"}), 403

    documented_columns = {c.column_name for c in dataset.columns}
    if not documented_columns:
        return jsonify({"error": "This dataset has no documented columns to query"}), 400

    body = request.get_json(force=True) or {}
    requested_cols = body.get("columns") or sorted(documented_columns)
    bad_cols = [c for c in requested_cols if c not in documented_columns]
    if bad_cols:
        return jsonify({"error": f"Unknown/undocumented columns: {bad_cols}"}), 400

    filters = body.get("filters", [])
    where_clauses = []
    params = {}
    for i, f in enumerate(filters):
        col = f.get("column")
        op = f.get("op", "=").lower()
        val = f.get("value")
        if col not in documented_columns:
            return jsonify({"error": f"Unknown/undocumented filter column: {col}"}), 400
        if op not in ALLOWED_OPERATORS:
            return jsonify({"error": f"Operator not allowed: {op}"}), 400
        param_name = f"p{i}"
        sql_op = "LIKE" if op == "like" else op
        where_clauses.append(f'"{col}" {sql_op} :{param_name}')
        params[param_name] = val

    limit = min(int(body.get("limit", 100)), current_app.config["MAX_QUERY_ROWS"])

    col_list = ", ".join(f'"{c}"' for c in requested_cols)
    sql = f'SELECT {col_list} FROM "{dataset.table_name}"'
    if where_clauses:
        sql += " WHERE " + " AND ".join(where_clauses)
    sql += " LIMIT :limit"
    params["limit"] = limit

    result = db.session.execute(text(sql), params)
    rows = [dict(row._mapping) for row in result]

    db.session.add(AccessLog(
        dataset_name=dataset.name,
        user_email=_requesting_user(),
        action="query",
        detail=str({"columns": requested_cols, "filters": filters}),
        row_count=len(rows),
    ))
    db.session.commit()

    return jsonify({"columns": requested_cols, "rows": rows, "row_count": len(rows)})
