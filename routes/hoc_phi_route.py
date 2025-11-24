# routes/hoc_phi_route.py
from flask import Blueprint, jsonify, request
from controllers.hoc_phi_controller import HocPhiController

hoc_phi_api = Blueprint("hoc_phi_api", __name__)


@hoc_phi_api.route("/hocphi/capdo/<int:capdo_id>", methods=["GET"])
def bang_gia_capdo(capdo_id):
    return jsonify(HocPhiController.bang_gia(capdo_id))


@hoc_phi_api.route("/hocphi/tra_cuu", methods=["GET"])
def tra_cuu_hoc_phi():
    try:
        capdo_id = int(request.args.get("capdo_id"))
        sotuan = int(request.args.get("sotuan"))
    except (TypeError, ValueError):
        return jsonify({"error": "Thiếu hoặc sai capdo_id/sotuan"}), 400

    data = HocPhiController.tra_cuu_gia(capdo_id, sotuan)
    if not data:
        return jsonify({"error": "Không tìm thấy bảng giá phù hợp"}), 404
    return jsonify(data)
