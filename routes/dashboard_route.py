from flask import Blueprint, render_template
from controllers.dashboard_controller import DashboardController

dashboard_page = Blueprint("dashboard_page", __name__)
dashboard_api = Blueprint("dashboard_api", __name__)

# ===== PAGE =====
@dashboard_page.route("/dashboard")
def dashboard():
    stats = DashboardController.get_stats()
    capdo = DashboardController.get_hocvien_by_capdo()
    lich_tuan = DashboardController.get_lich_tuan()
    top_gv = DashboardController.get_top_gv()

    return render_template(
        "dashboard/dashboard.html",
        stats=stats,
        capdo=capdo,
        lich_tuan=lich_tuan,
        top_gv=top_gv
    )
