# routes/hoc_phi_route.py

from flask import Blueprint, jsonify, request, render_template, redirect, url_for
from controllers.hoc_phi_controller import HocPhiController
from controllers.ca_hoc_chuan_controller import CaHocChuanController
from controllers.hoc_vien_controller import HocVienController
from controllers.lich_su_hoc_phi_controller import LichSuHocPhiController
from controllers.lop_controller import LopController
from controllers.cap_do_controller import CapDoController

# =========================
#       API (JSON)
# =========================
hoc_phi_api = Blueprint("hoc_phi_api", __name__)

@hoc_phi_api.route("/hocphi/search")
def api_hocphi_search():
    kw = request.args.get("kw", "")
    data = HocPhiController.search(kw)

    if not data:
        return jsonify({"status": "error", "message": "Không tìm thấy học viên"})

    return jsonify({"status": "success", "data": data})


@hoc_phi_api.route("/hocphi/create", methods=["POST"])
def api_hocphi_create():
    data = request.get_json()

    try:
        hp_id = HocPhiController.create(data)
        if hp_id:
            return jsonify({"status": "success", "hp_id": hp_id})
        else:
            return jsonify({"status": "error", "message": "Không thể lưu học phí"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})


@hoc_phi_api.route("/hocphi/tinh")
def api_hocphi_tinh():
    lop_id = int(request.args.get("lop_id"))
    capdo_id = int(request.args.get("capdo_id"))
    so_tuan = int(request.args.get("so_tuan"))

    data = HocPhiController.tinh_hoc_phi(lop_id, capdo_id, so_tuan)

    if not data:
        return jsonify({"status": "error", "message": "Không tìm thấy bảng giá học phí"})

    return jsonify({"status": "success", "data": data})


@hoc_phi_api.route("/hocphi/so_buoi")
def api_so_buoi():
    ca_id = int(request.args.get("ca_id"))
    ca = CaHocChuanController.get_by_id(ca_id)
    return jsonify({"status": "success", "data": {"so_buoi_tuan": ca["SoBuoi"]}})


@hoc_phi_api.route("/hocphi/don_gia_buoi")
def api_don_gia_buoi():
    capdo_id = int(request.args.get("capdo_id"))
    so_tuan = int(request.args.get("so_tuan"))
    ca_id = int(request.args.get("ca_id"))

    data, err = HocPhiController.get_don_gia_buoi(capdo_id, so_tuan, ca_id)

    if err:
        return jsonify({"status": "error", "message": err}), 400

    return jsonify({"status": "success", "data": data})


@hoc_phi_api.route("/hocphi/all_hocvien")
def api_all_hocvien():
    hv = HocVienController.get_all()
    return jsonify({"status": "success", "data": hv})


@hoc_phi_api.route("/hocphi/lich_su")
def api_lich_su_hoc_phi():
    hv_id = request.args.get("hv_id", "").strip()

    if not hv_id:
        return jsonify({"status": "error", "message": "Thiếu hv_id"})

    try:
        hv_id = int(hv_id)
    except:
        return jsonify({"status": "error", "message": "hv_id không hợp lệ"})

    data = HocPhiController.get_lich_su(hv_id)
    return jsonify({"status": "success", "data": data})


@hoc_phi_api.route("/hocphi/sap-het")
def api_sap_het():
    data = HocPhiController.sap_het()
    return {"status": "success", "data": data}


@hoc_phi_api.route("/hocphi/het")
def api_het():
    data = HocPhiController.het()
    return {"status": "success", "data": data}


# API thêm học phí mới (gia hạn từ trang chi tiết)
@hoc_phi_api.route("/hocphi/them/<int:hv_id>/<int:lop_id>", methods=["POST"])
def api_them_hocphi(hv_id, lop_id):
    data = request.json
    HocPhiController.add(hv_id, lop_id, data)
    return {"status": "success", "message": "Gia hạn học phí thành công!"}


# API thu học phí (trang đóng học phí)
@hoc_phi_api.route("/hocphi/dong", methods=["POST"])
def api_dong_hoc_phi():
    data = request.json
    HocPhiController.dong_hoc_phi(data)
    return {"status": "success", "message": "Thu học phí thành công!"}


# =========================
#       PAGE (HTML)
# =========================
hoc_phi_page = Blueprint("hoc_phi_page", __name__)

# Trang đóng học phí (admin dùng)
@hoc_phi_page.route("/hocphi/dong")
def page_dong_hoc_phi():
    return render_template("hocphi/dong_hoc_phi.html", title="Đóng học phí")


# Trang chi tiết học phí 1 học viên - 1 lớp
@hoc_phi_page.route("/hocphi/chitiet/<int:hv_id>/<int:lop_id>")
def page_hocphi_chitiet(hv_id, lop_id):
    hv, lop, hp, lich_su = HocPhiController.chi_tiet(hv_id, lop_id)
    return render_template(
        "hocphi/hocphi_chitiet.html",
        hv=hv, lop=lop, hp=hp, lichsu=lich_su
    )


# Trang biên lai
@hoc_phi_page.route("/hocphi/bien_lai/<int:hp_id>")
def xem_bien_lai(hp_id):
    hp = LichSuHocPhiController.get_by_id(hp_id)
    if not hp:
        return "Không tìm thấy biên lai", 404

    hv = HocVienController.get_by_id(hp["HV_ID"])
    lop = LopController.get_lop(hp["LOP_ID"])
    capdo = CapDoController.get_by_id(hp["CAPDO_ID"])

    return render_template(
        "hocphi/bien_lai.html",
        hp=hp,
        hv=hv,
        lop=lop,
        capdo=capdo,
    )


# Trang học viên sắp hết học phí
@hoc_phi_page.route("/hocphi/sap-het")
def page_hocphi_saphet():
    data = HocPhiController.sap_het()
    return render_template("hocphi/hocphi_saphet.html", ds=data)


# Trang học viên đã hết học phí
@hoc_phi_page.route("/hocphi/het")
def page_hocphi_het():
    data = HocPhiController.het()
    return render_template("hocphi/hocphi_dahet.html", ds=data)


# Trang Quản lý học phí tổng quan
@hoc_phi_page.route("/hocphi/quan-ly")
def page_hocphi_quanly():
    ds = HocPhiController.tong_quan()
    stats = HocPhiController.thong_ke()
    return render_template(
        "hocphi/hocphi_quanly.html",
        data=ds,
        stats=stats
    )


# Trang Lịch học (dựa trên NgayBatDau / NgayKetThuc + thứ học)
@hoc_phi_page.route("/hocphi/lich-hoc/<int:hv_id>/<int:lop_id>")
def page_hocphi_lich_hoc(hv_id, lop_id):
    hv, lop, lich = HocPhiController.lich_hoc(hv_id, lop_id)
    return render_template(
        "hocphi/lich_hoc.html",
        hv=hv, lop=lop, lich=lich
    )

