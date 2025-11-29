from flask import Blueprint, request, render_template
from controllers.banggia_hocphi_controller import BangGiaHocPhiController
from controllers.cap_do_controller import CapDoController

banggia_hocphi_page = Blueprint("banggia_hocphi_page", __name__)
banggia_hocphi_api = Blueprint("banggia_hocphi_api", __name__)


# GIAO DIỆN
@banggia_hocphi_page.route("/banggiahocphi")
def page_banggia():
    capdo = CapDoController.get_all()
    return render_template("hocphi/bang_gia.html", capdo=capdo)


# API GET
@banggia_hocphi_api.route("/banggiahocphi/get")
def api_get():
    data = BangGiaHocPhiController.get_all()
    return {"status": "success", "data": data}


# API ADD
@banggia_hocphi_api.route("/banggiahocphi/add", methods=["POST"])
def api_add():
    return BangGiaHocPhiController.add(request.json)


# API UPDATE
@banggia_hocphi_api.route("/banggiahocphi/update/<int:hp_id>", methods=["POST"])
def api_update(hp_id):
    return BangGiaHocPhiController.update(hp_id, request.json)


# API DELETE
@banggia_hocphi_api.route("/banggiahocphi/delete/<int:hp_id>", methods=["DELETE"])
def api_delete(hp_id):
    return BangGiaHocPhiController.delete(hp_id)
