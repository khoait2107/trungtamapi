from flask import Blueprint, jsonify, render_template
from flask import request, redirect
from controllers.giao_vien_controller import GiaoVienController

giaovien_api = Blueprint("giaovien_api", __name__)
giaovien_page = Blueprint("giaovien_page", __name__)

@giaovien_api.route("/giaovien/list")
def api_gv_list():
    data = GiaoVienController.get_all()
    return jsonify({"status": "success", "data": data})

@giaovien_api.route("/giaovien/xoa/<int:gv_id>", methods=["DELETE"])
def api_delete_gv(gv_id):
    ok = GiaoVienController.delete(gv_id)
    return jsonify({"status": "success"}) if ok else jsonify({"status": "error"})


@giaovien_page.route("/giaovien")
def giaovien_list_page():
    return render_template("giaovien/giao_vien_list.html")

@giaovien_page.route("/giaovien/xoa/<int:gv_id>")
def giaovien_delete(gv_id):
    GiaoVienController.delete(gv_id)
    return render_template("giaovien/giao_vien_list.html", message="Xóa giáo viên thành công!")

@giaovien_page.route("/giaovien/sua/<int:gv_id>")
def sua_giaovien_page(gv_id):
    gv = GiaoVienController.get_by_id(gv_id)
    if not gv:
        return "Không tìm thấy giáo viên", 404
    return render_template("giaovien/giaovien_edit.html", gv=gv)

@giaovien_page.route("/giaovien/update/<int:gv_id>", methods=["POST"])
def update_giaovien(gv_id):
    form = request.form.to_dict()
    GiaoVienController.update(gv_id, form)
    return redirect(f"/giaovien/chitiet/{gv_id}")

@giaovien_page.route("/giaovien/chitiet/<int:gv_id>")
def chitiet_gv(gv_id):
    gv = GiaoVienController.get_by_id(gv_id)
    if not gv:
        return "Không tìm thấy giáo viên", 404

    stat = GiaoVienController.get_statistic(gv_id)

    return render_template(
        "giaovien/giaovien_chitiet.html",
        gv=gv,
        so_lop=stat["so_lop"],
        so_buoi_thang=stat["so_buoi_thang"],
        danh_sach_lop=stat["danh_sach_lop"],
        lich_tuan=stat["lich_tuan"]
    )

