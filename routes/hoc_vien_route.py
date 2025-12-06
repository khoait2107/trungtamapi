# routes/hoc_vien_route.py
from flask import Blueprint, jsonify, render_template
from flask import request,redirect
from controllers.hoc_vien_controller import HocVienController


# API JSON
hoc_vien_api = Blueprint("hoc_vien_api", __name__)

@hoc_vien_api.route("/hocvien", methods=["GET"])
def list_hoc_vien():
    return jsonify(HocVienController.list_hoc_vien())


@hoc_vien_api.route("/hocvien/all")
def api_hocvien_all():
    data = HocVienController.get_all()
    return jsonify({
        "status": "success",
        "data": data
    })
@hoc_vien_api.route("/hocvien/list-with-lop")
def api_hocvien_list_with_lop():
    data = HocVienController.get_all_with_lop()
    return jsonify({
        "status": "success",
        "data": data
    })
# ---- API LẤY THÔNG TIN 1 HỌC VIÊN ----
@hoc_vien_api.route("/hocvien/<int:hv_id>", methods=["GET"])
def api_hocvien_info(hv_id):
    data = HocVienController.get_hoc_vien(hv_id)
    if not data:
        return jsonify({"status": "error", "message": "Không tìm thấy học viên"}), 404
    return jsonify({"status": "success", "data": data})


@hoc_vien_api.route("/hocvien/lop/<int:hv_id>")
def api_hocvien_lop(hv_id):
    data = HocVienController.get_lop_by_hocvien(hv_id)
    return jsonify({"status": "success", "data": data})

@hoc_vien_api.route("/hocvien/hocphi/<int:hv_id>")
def api_hocvien_hocphi(hv_id):
    data = HocVienController.get_hocphi(hv_id)
    return jsonify({"status": "success", "data": data})

@hoc_vien_api.route("/hocvien/add", methods=["POST"])
def api_add_hocvien():
    try:
        data = request.get_json()
        result = HocVienController.add_hocvien(data)

        if result:
            return jsonify({"status": "success"})
        else:
            return jsonify({"status": "error", "message": "Không thể thêm học viên!"})

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})
    
@hoc_vien_api.route("/hocvien/import", methods=["POST"])
def api_import_hocvien():
    try:
        file = request.files.get("file")
        if not file:
            return jsonify({"status": "error", "message": "Không tìm thấy file upload!"})

        result = HocVienController.import_from_excel(file)
        return jsonify(result)

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

# PAGE HTML
hocvien_page = Blueprint("hocvien_page", __name__)

@hocvien_page.route("/hocvien/danhsach")
def hocvien_list():
    return render_template("hocvien/hocvien_list.html", title="Danh sách học viên")

# ➕ THÊM MỚI HỌC VIÊN
@hocvien_page.route("/hocvien/them")
def them_hoc_vien_page():
    
    return render_template("hocvien/them_học_vien.html",title="Thêm mới học viên")

# HIỂN THỊ TRANG CHI TIẾT HỌC VIÊN
@hocvien_page.route("/hocvien/chitiet/<int:hv_id>")
def hocvien_chitiet(hv_id):
    data = HocVienController.get_by_id(hv_id)
    lop = HocVienController.get_lop_by_hocvien(hv_id)

    return render_template("hocvien/chitiet.html", hv=data,lop=lop)

@hocvien_page.route("/hocvien/<int:hv_id>/xep-lop", methods=["GET", "POST"])
def xep_lop(hv_id):
    if request.method == "POST":
        lop_id = request.form.get("lop_id")
        HocVienController.xep_lop(hv_id, lop_id)
        return redirect(f"/hocvien/chitiet/{hv_id}")

    hv = HocVienController.get_by_id(hv_id)
    ds_lop = HocVienController.ds_lop_chuaxep()

    return render_template("hocvien/xep_lop.html",
                           hv=hv,
                           ds_lop=ds_lop)

@hocvien_page.route("/hocvien/xep-lop")
def page_xep_lop():
    return render_template("hocvien/xep_lop_list.html")

@hocvien_page.route("/hocvien/sua/<int:hv_id>")
def sua_hocvien_page(hv_id):
    data = HocVienController.get_by_id(hv_id)
    if not data:
        return "Không tìm thấy học viên", 404
    return render_template("hocvien/hocvien_edit.html", hv=data)
@hocvien_page.route("/hocvien/update/<int:hv_id>", methods=["POST"])
def update_hocvien(hv_id):
    form = request.form.to_dict()

    # Chuyển dd/mm/yyyy thành yyyy-mm-dd (nếu cần)
    def convert_date(d):
        try:
            dd, mm, yy = d.split("/")
            return f"{yy}-{mm}-{dd}"
        except:
            return d  # giữ nguyên nếu sai format

    form["NgaySinh"] = convert_date(form.get("NgaySinh", ""))
    form["NgayBatDau"] = convert_date(form.get("NgayBatDau", ""))

    HocVienController.update(hv_id, form)
    return redirect(f"/hocvien/chitiet/{hv_id}")
# ✅ TRANG IMPORT HỌC VIÊN
@hocvien_page.route("/hocvien/import")
def import_hocvien_page():
    return render_template("hocvien/import_hoc_vien.html", title="Import học viên")
