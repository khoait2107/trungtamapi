from flask import Blueprint, request, jsonify,render_template
from controllers.role_controller import RoleController

role_api = Blueprint("role_api", __name__)

# Lấy danh sách quyền của chức danh
@role_api.route("/roles/<int:role_id>/permissions")
def get_permissions(role_id):
    return jsonify(RoleController.get_permissions(role_id))

# Lưu phân quyền
@role_api.route("/roles/<int:role_id>/permissions/save", methods=["POST"])
def save_permissions(role_id):
    data = request.json
    RoleController.save_permissions(role_id, data.get("features", []))
    return {"message": "Lưu phân quyền thành công!"}

role_page = Blueprint("role_page", __name__)

# ============================
# 1) TRANG HIỂN THỊ PHÂN QUYỀN
# ============================
@role_page.route("/phan-quyen")
def page_phan_quyen():
    # Lấy danh sách chức danh
    roles = RoleController.get_all_roles()

    # Render giao diện (chỉ load danh sách role), JS sẽ gọi API để load quyền
    return render_template("hethong/phan_quyen.html", roles=roles)