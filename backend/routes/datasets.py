from flask import Blueprint, request, jsonify
from sqlalchemy import or_
from models import db, Dataset, DatasetColumn, AccessLog

datasets_bp = Blueprint("datasets", __name__)


def _requesting_user():
    """Pulls the caller's identity from a header set by the auth/gateway layer.
    Swap this out for real SSO/JWT parsing in production."""
    return request.headers.get("X-User-Email", "anonymous@unknown")


@datasets_bp.route("/api/datasets", methods=["GET"])
def search_datasets():
    """Search datasets by name, owner team, or column description.
    Query params: q (free text), owner (exact team filter)
    """
    q = request.args.get("q", "").strip()
    owner = request.args.get("owner", "").strip()

    query = Dataset.query
    if owner:
        query = query.filter(Dataset.owner_team.ilike(owner))

    if q:
        like = f"%{q}%"
        # match on dataset name/description/tags OR any child column's name/description
        query = query.outerjoin(DatasetColumn).filter(
            or_(
                Dataset.name.ilike(like),
                Dataset.description.ilike(like),
                Dataset.tags.ilike(like),
                DatasetColumn.column_name.ilike(like),
                DatasetColumn.description.ilike(like),
            )
        ).distinct()

    results = query.order_by(Dataset.name.asc()).all()
    return jsonify([d.to_dict() for d in results])


@datasets_bp.route("/api/datasets/<string:name>", methods=["GET"])
def get_dataset(name):
    dataset = Dataset.query.filter_by(name=name).first_or_404()

    db.session.add(AccessLog(
        dataset_name=dataset.name,
        user_email=_requesting_user(),
        action="view",
    ))
    db.session.commit()

    return jsonify(dataset.to_dict(include_columns=True))


@datasets_bp.route("/api/datasets", methods=["POST"])
def create_dataset():
    """Register a new dataset in the catalog. Expects:
    {
      "name": ..., "table_name": ..., "description": ..., "owner_team": ...,
      "owner_contact": ..., "tags": "a,b,c",
      "columns": [{"column_name":..., "data_type":..., "description":..., "is_pii": bool}, ...]
    }
    """
    body = request.get_json(force=True)
    required = ["name", "table_name", "owner_team"]
    missing = [f for f in required if not body.get(f)]
    if missing:
        return jsonify({"error": f"Missing required fields: {missing}"}), 400

    if Dataset.query.filter_by(name=body["name"]).first():
        return jsonify({"error": "A dataset with this name already exists"}), 409

    dataset = Dataset(
        name=body["name"],
        table_name=body["table_name"],
        description=body.get("description", ""),
        owner_team=body["owner_team"],
        owner_contact=body.get("owner_contact", ""),
        tags=",".join(body.get("tags", [])) if isinstance(body.get("tags"), list) else body.get("tags", ""),
    )
    for col in body.get("columns", []):
        dataset.columns.append(DatasetColumn(
            column_name=col.get("column_name"),
            data_type=col.get("data_type", ""),
            description=col.get("description", ""),
            is_pii=bool(col.get("is_pii", False)),
        ))

    db.session.add(dataset)
    db.session.commit()
    return jsonify(dataset.to_dict(include_columns=True)), 201
