from flask import Blueprint, jsonify, render_template
from flask import request, redirect
from controllers.giao_vien_controller import GiaoVienController

giaovien_api = Blueprint("giaovien_api", __name__)


@giaovien_api.route("/giaovien/list")
def api_gv_list():
    data = GiaoVienController.get_all()
    return jsonify({"status": "success", "data": data})

@giaovien_api.route("/giaovien/xoa/<int:gv_id>", methods=["DELETE"])
def api_delete_gv(gv_id):
    ok = GiaoVienController.delete(gv_id)
    return jsonify({"status": "success"}) if ok else jsonify({"status": "error"})
# API: danh sách GV chưa nhận lớp
@giaovien_api.route("/giaovien/chua-phan-cong")
def api_gv_chua_phan_cong():
    data = GiaoVienController.giao_vien_chua_phan_cong()
    return {"status": "success", "data": data}

# API: danh sách lớp chưa có GV
@giaovien_api.route("/giaovien/chua-co-gv")
def api_lop_chua_co_gv():
    data = GiaoVienController.lop_chua_co_gv()
    return {"status": "success", "data": data}

# API: phân công giáo viên
@giaovien_api.route("/giaovien/phancong/<int:gv_id>", methods=["POST"])
def api_phan_cong(gv_id):
    lop_id = request.json.get("lop_id")
    result = GiaoVienController.phan_cong(gv_id, lop_id)
    return result

# API: danh sách GV khả dụng theo ca
@giaovien_api.route("/giaovien/kha-dung-theo-ca")
def api_gv_kha_dung_theo_ca():
    ca_id = request.args.get("ca_id")
    data = GiaoVienController.giao_vien_kha_dung_theo_ca(ca_id)
    return {"status": "success", "data": data}

#API: Thêm giáo viên
@giaovien_api.route("/giaovien/add", methods=["POST"])
def api_them_giaovien():
    form = request.json
    new_gv_id = GiaoVienController.create(form)
    if new_gv_id:
        return {"status": "success", "gv_id": new_gv_id}
    else:
        return {"status": "error", "message": "Thêm giáo viên thất bại"}
## PAGE ROUTES
giaovien_page = Blueprint("giaovien_page", __name__)

@giaovien_page.route("/giaovien/them")
def giaovien_list_page():
    return render_template("giaovien/them_giao_vien.html")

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


@giaovien_page.route("/giaovien/<int:gv_id>/lich-tuan")
def api_lich_tuan_page(gv_id):
    data = GiaoVienController.get_lich_tuan(gv_id)
    return {"status": "success", "data": data}

@giaovien_page.route("/giaovien/lichday")
def page_lich_day():
    ds_gv = GiaoVienController.get_all()  # hoặc hàm bạn đang dùng
    return render_template("giaovien/lich_day.html", ds_gv=ds_gv)

@giaovien_page.route("/giaovien/chua-nhan-lop")
def page_gv_chua_nhan_lop():
    return render_template("giaovien/gv_chua_phan_cong.html")

@giaovien_page.route("/giaovien/thay-gv")
def page_thay_gv():
    return render_template("giaovien/thay_gv.html")

