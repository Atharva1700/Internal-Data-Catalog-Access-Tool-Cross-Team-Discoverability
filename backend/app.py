from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from models import db
from routes.datasets import datasets_bp
from routes.query import query_bp
from routes.access_log import access_log_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)
    db.init_app(app)

    app.register_blueprint(datasets_bp)
    app.register_blueprint(query_bp)
    app.register_blueprint(access_log_bp)

    @app.route("/api/health")
    def health():
        return jsonify({"status": "ok"})

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
