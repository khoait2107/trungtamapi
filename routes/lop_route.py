from flask import Blueprint, jsonify, render_template
from controllers.lop_controller import LopController
from controllers.diem_danh_controller import DiemDanhController
from controllers.cap_do_controller import CapDoController
from flask import request, redirect


lop_api = Blueprint("lop_api", __name__)
lop_page = Blueprint("lop_page", __name__)

# ===== API =====
@lop_api.route("/lop", methods=["GET"])
def api_list_lop():
    data=LopController.list_lop()
    return jsonify({
        "status": "success",
        "data": data
    })
@lop_api.route("/lop/<int:lop_id>", methods=["GET"])
def api_get_lop(lop_id):
    data = LopController.get_lop(lop_id)
    return jsonify(data)

@lop_api.route("/lop/<int:lop_id>/buoi", methods=["GET"])
def api_buoi(lop_id):
    return jsonify(LopController.buoi_cua_lop(lop_id))

@lop_api.route("/lop/<int:lop_id>/hocvien", methods=["GET"])
def api_hocvien_trong_lop(lop_id):
    data = LopController.hocvien_trong_lop(lop_id)
    return jsonify(data)

@lop_api.route("/lop/thay-gv/<int:lop_id>", methods=["POST"])
def api_thay_gv(lop_id):
    gv_id = request.json.get("gv_id")
    LopController.thay_giao_vien(lop_id, gv_id)

    return {
        "status": "success",
        "message": "Thay giáo viên thành công!"
    }

@lop_api.route("/lop/dang-day")
def api_lop_dang_day():
    data = LopController.lop_dang_day()   # hàm bạn viết trong controller
    return {"status": "success", "data": data}

@lop_api.route("/lop/chua-co-gv")
def api_lop_chua_co_gv():
    data = LopController.lop_chua_co_gv()
    return {"status": "success", "data": data}

@lop_api.route("/lop/<int:lop_id>/hocvien/xoa", methods=["POST"])
def api_xoa_hocvien(lop_id):
    data = request.get_json()
    hv_id = data.get("hv_id")

    try:
        LopController.xoa_hoc_vien(lop_id, hv_id)
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})

@lop_api.route("/lop/<int:lop_id>/hocvien/them", methods=["POST"])
def api_them_nhieu_hocvien(lop_id):
    data = request.get_json()
    hv_ids = data.get("hv_ids", [])

    added = LopController.them_nhieu_hocvien(lop_id, hv_ids)

    # Trả về danh sách học viên mới để render vào bảng
    hv_list = LopController.hocvien_trong_lop(lop_id)

    return jsonify({
        "success": True,
        "added": added,
        "hocvien": hv_list
    })
@lop_api.route("/api/lop/<int:lop_id>/hocvien/danhsach")
def api_ds_hocvien(lop_id):
    ds = LopController.hocvien_trong_lop(lop_id)
    return jsonify(ds)

@lop_api.route("/lop/tao", methods=["POST"])
def api_tao_lop():
    data = request.get_json()

    # Chuyển dd/mm/yyyy -> yyyy-mm-dd
    ngay = data.get("NgayKhaiGiang")
    d, m, y = ngay.split("/")
    ngay_sql = f"{y}-{m}-{d}"

    form = {
        "TenLop": data.get("TenLop"),
        "CAPDO_ID": data.get("CAPDO_ID"),
        "COSO_ID": data.get("COSO_ID"),
        "CA_ID": data.get("CA_ID"),
        "GV_ID": data.get("GV_ID"),    # nếu có
        "NgayKhaiGiang": ngay_sql,
        "GhiChu": data.get("GhiChu")
    }

    lop_id = LopController.tao_lop(form)
    lop_info = LopController.get_lop_info(lop_id)   # tự viết hàm lấy đủ thông tin

    return jsonify({
        "success": True,
        "lop": lop_info
    })

@lop_api.route("/lop/xoa/<int:lop_id>", methods=["POST"])
def lop_xoa_api(lop_id):
    ok = LopController.xoa_lop(lop_id)
    return jsonify({
        "success": ok
    })


# ===== PAGE =====
@lop_page.route("/lop")
def lop_danhsach():
    ds = LopController.list_lop()               # danh sách lớp
    danh_sach_gv = LopController.danh_sach_gv() # danh sách giáo viên
    so_gv = LopController.dem_gv()              # tổng GV
    tong_hocvien = LopController.dem_hocvien()  # tổng HV
    capdo=CapDoController.get_all()
    return render_template(
        "lop/list.html",
        ds=ds,
        danh_sach_gv=danh_sach_gv,
        so_gv=so_gv,
        tong_hocvien=tong_hocvien,
        capdo=capdo,

    )


@lop_page.route("/lop/<int:lop_id>/hocvien")
def page_hocvien_trong_lop(lop_id):
    ds = LopController.hocvien_trong_lop(lop_id)
    lop_info = LopController.get_lop(lop_id)
    return render_template("lop/hocvien_lop.html",
                           ds=ds,
                           lop_id=lop_id,
                           lop=lop_info)

@lop_page.route("/lop/<int:lop_id>/them-hocvienchuacolop", methods=["GET", "POST"])
def lop_them_hocvien(lop_id):
    if request.method == "POST":
        hv_id = request.form.get("hv_id")
        LopController.them_hoc_vien_vao_lop(hv_id, lop_id)
        return redirect(f"/lop/{lop_id}/hocvien?new={hv_id}")
    ds_hv = LopController.hocvien_chua_co_lop(lop_id)
    return render_template("lop/them_hocvien.html", ds_hv=ds_hv, lop_id=lop_id)

@lop_page.route("/lop/<int:lop_id>/them-hocvien", methods=["POST"])
def them_nhieu_hocvien(lop_id):
    hv_ids_raw = request.form.get("hv_ids", "")
    hv_ids = [int(x) for x in hv_ids_raw.split(",") if x.strip()]

    added = LopController.them_nhieu_hocvien(lop_id, hv_ids)

    # highlight học viên cuối cùng được thêm
    last_id = added[-1] if added else None
    return redirect(f"/lop/{lop_id}/hocvien?new={last_id}")

@lop_page.route("/lop/<int:lop_id>/xoa-hocvien/<int:hv_id>")
def lop_xoa_hocvien(lop_id, hv_id):
    LopController.xoa_hoc_vien(lop_id, hv_id)
    return redirect(f"/lop/chitiet/{lop_id}/hocvien")

@lop_page.route("/lop/xoa/<int:lop_id>")
def lop_xoa(lop_id):
    LopController.xoa_lop(lop_id)
    return redirect("/lop")

@lop_page.route("/lop/tao", methods=["GET", "POST"])
def tao_lop():
    if request.method == "POST":
        LopController.tao_lop(request.form)
        return redirect("/lop")

    # Lấy dữ liệu liên quan để fill dropdown
    ds_capdo = LopController.ds_capdo()
    ds_coso  = LopController.ds_coso()
    ds_ca    = LopController.ds_ca()

    return render_template(
        "lop/tao_lop.html",
        ds_capdo=ds_capdo,
        ds_coso=ds_coso,
        ds_ca=ds_ca,
    
    )

@lop_page.route("/lop/<int:lop_id>/buoi-hoc")
def page_buoi_cua_lop(lop_id):
    ds_buoi = LopController.buoi_cua_lop(lop_id)
    lop_info = LopController.get_lop(lop_id)
    return render_template("lop/buoi_lop.html",
                           ds_buoi=ds_buoi,
                           lop=lop_info)

from datetime import datetime

@lop_page.route("/lop/<int:lop_id>/diem-danh-tong-hop")
def page_diemdanh_tonghop(lop_id):
    ds_hocvien = LopController.hocvien_trong_lop(lop_id)
    ds_buoi_raw = LopController.buoi_cua_lop(lop_id)

    # 1) Sắp xếp tăng dần theo ngày
    ds_buoi = sorted(ds_buoi_raw, key=lambda x: x["NgayHoc"])

    # 2) Tính weekday + format dd/mm/yyyy
    for b in ds_buoi:
        d = datetime.strptime(b["NgayHoc"], "%Y-%m-%d")
        b["NgayDDMMYYYY"] = d.strftime("%d/%m/%Y")
        b["Thu"] = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ nhật"][d.weekday()]

    # Load điểm danh
    data = {}
    for b in ds_buoi:
        dd = DiemDanhController.get_by_buoi(b["Buoi_ID"])
        data[b["Buoi_ID"]] = { row["HV_ID"]: row["TrangThai"] for row in dd }

    return render_template("lop/diemdanh_tonghop.html",
                           ds_hocvien=ds_hocvien,
                           ds_buoi=ds_buoi,
                           dd=data)

@lop_page.route("/lop/chitiet/<int:lop_id>")
def page_chi_tiet_lop(lop_id):
    lop, lichsu = LopController.get_lop(lop_id)

    return render_template(
        "lop/chi_tiet_lop.html",
        lop=lop,
        lichsu=lichsu
    )
