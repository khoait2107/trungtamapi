from flask import Blueprint, request, jsonify, render_template
from controllers.buoi_hoc_controller import BuoiHocController
from controllers.diem_danh_controller import DiemDanhController

from models.hoc_vien import HocVien

buoi_page = Blueprint("buoi_page", __name__, template_folder="../templates")
buoi_api = Blueprint("buoi_api", __name__)

# ============ PAGE ============

@buoi_page.route("/buoi-hoc/tao")
def page_tao_buoi():
    return render_template("buoihoc/tao_buoi.html")


@buoi_page.route("/buoi-hoc/<int:buoi_id>/diem-danh")
def page_diem_danh(buoi_id):
    buoi = BuoiHocController.get_buoi(buoi_id)
    print("BUOI:", buoi)   # <-- thêm dòng này
    ds_hocvien = BuoiHocController.get_hocvien_theo_lop(buoi["LOP_ID"])
    return render_template("/buoihoc/diem_danh.html",
                       buoi=buoi,
                       hocviens=ds_hocvien)

# ============ API ============

@buoi_api.route("/buoi-hoc/create", methods=["POST"])
def api_create_buoi():
    data = request.get_json()
    buoi_id = BuoiHocController.create(data)
    return jsonify({"status": "success", "Buoi_ID": buoi_id})


@buoi_api.route("/diem-danh/save/<int:buoi_id>", methods=["POST"])
def api_save_diemdanh(buoi_id):
    data = request.get_json()
    ok = DiemDanhController.save(buoi_id, data)
    return jsonify({"status": "success" if ok else "error"})

@buoi_api.route("/buoi-hoc/create-multi", methods=["POST"])
def api_create_multi():
    data = request.get_json()
    lop_ids = data.get("LopIDs", [])
    ngay = data.get("NgayHoc")

    created = []

    for lop_id in lop_ids:
        new_id = BuoiHocController.create({
            "LOP_ID": lop_id,
            "NgayHoc": ngay
        })
        created.append(new_id)

    return jsonify({
        "status": "success",
        "created": created
    })
@buoi_api.route("/buoi-hoc/<int:buoi_id>/delete", methods=["DELETE"])
def api_xoa_buoi(buoi_id):
    try:
        BuoiHocController.delete(buoi_id)
        return {"status": "success"}
    except Exception as e:
        return {"status": "error", "message": str(e)}
    
@buoi_api.route("/buoi-hoc/check-today/<int:lop_id>")
def check_buoi_today(lop_id):
    from datetime import date
    today = date.today().isoformat()
    result = BuoiHocController.get_buoi_theo_lop_va_ngay(lop_id, today)

    if result:
        return {"status": "exists", "Buoi_ID": result["Buoi_ID"]}
    else:
        return {"status": "missing"}
