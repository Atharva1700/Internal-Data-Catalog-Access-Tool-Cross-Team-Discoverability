from flask import Blueprint, request, jsonify
from models import AccessLog

access_log_bp = Blueprint("access_log", __name__)


@access_log_bp.route("/api/access-log", methods=["GET"])
def list_access_log():
    """Who accessed what and when. Supports optional filters:
    ?dataset=<name>&user=<email>&limit=<n>
    """
    query = AccessLog.query
    dataset = request.args.get("dataset")
    user = request.args.get("user")
    limit = min(int(request.args.get("limit", 200)), 1000)

    if dataset:
        query = query.filter_by(dataset_name=dataset)
    if user:
        query = query.filter_by(user_email=user)

    entries = query.order_by(AccessLog.created_at.desc()).limit(limit).all()
    return jsonify([e.to_dict() for e in entries])
