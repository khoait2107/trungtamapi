from flask import Blueprint, request, jsonify
from controllers.import_controller import import_hocvien

import_bp = Blueprint("import_bp", __name__)

@import_bp.route("/api/import/hocvien", methods=["POST"])
def import_hocvien_api():
    data = request.json.get("data", [])
    result = import_hocvien(data)
    return jsonify(result)
