from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Dataset(db.Model):
    """A registered, discoverable dataset (typically one physical DB table)."""
    __tablename__ = "catalog_datasets"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False, index=True)
    table_name = db.Column(db.String(120), nullable=False)  # actual underlying table
    description = db.Column(db.Text, default="")
    owner_team = db.Column(db.String(120), nullable=False, index=True)
    owner_contact = db.Column(db.String(200), default="")
    tags = db.Column(db.String(300), default="")  # comma-separated
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    columns = db.relationship("DatasetColumn", backref="dataset", cascade="all, delete-orphan")

    def to_dict(self, include_columns=False):
        data = {
            "id": self.id,
            "name": self.name,
            "table_name": self.table_name,
            "description": self.description,
            "owner_team": self.owner_team,
            "owner_contact": self.owner_contact,
            "tags": [t.strip() for t in self.tags.split(",") if t.strip()],
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_columns:
            data["columns"] = [c.to_dict() for c in self.columns]
        return data


class DatasetColumn(db.Model):
    """A documented column within a dataset."""
    __tablename__ = "catalog_dataset_columns"

    id = db.Column(db.Integer, primary_key=True)
    dataset_id = db.Column(db.Integer, db.ForeignKey("catalog_datasets.id"), nullable=False)
    column_name = db.Column(db.String(120), nullable=False)
    data_type = db.Column(db.String(60), default="")
    description = db.Column(db.Text, default="")
    is_pii = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {
            "column_name": self.column_name,
            "data_type": self.data_type,
            "description": self.description,
            "is_pii": self.is_pii,
        }


class AccessLog(db.Model):
    """Records who looked at / queried which dataset, and when."""
    __tablename__ = "catalog_access_log"

    id = db.Column(db.Integer, primary_key=True)
    dataset_name = db.Column(db.String(120), nullable=False, index=True)
    user_email = db.Column(db.String(200), nullable=False, index=True)
    action = db.Column(db.String(40), nullable=False)  # "view" | "query"
    detail = db.Column(db.Text, default="")  # e.g. the SQL filters used
    row_count = db.Column(db.Integer, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "dataset_name": self.dataset_name,
            "user_email": self.user_email,
            "action": self.action,
            "detail": self.detail,
            "row_count": self.row_count,
            "created_at": self.created_at.isoformat(),
        }
