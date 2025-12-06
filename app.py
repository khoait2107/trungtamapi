from flask import Flask, render_template
from config.database import init_app

# Import cả API và PAGE
from routes.hoc_vien_route import hoc_vien_api, hocvien_page
from routes.lop_route import lop_page, lop_api
from routes.buoi_hoc_route import buoi_page, buoi_api
from routes.diem_danh_route import diem_danh_page, diem_danh_api
from routes.giao_vien_route import giaovien_api, giaovien_page
from routes.hoc_phi_route import hoc_phi_api, hoc_phi_page
from routes.banggia_hocphi_route import banggia_hocphi_page, banggia_hocphi_api
from routes.dashboard_route import dashboard_page,dashboard_api
from routes.role_route import role_api, role_page

app = Flask(__name__)
init_app(app)

@app.route("/")
def index():
    return render_template("index.html")

# Đăng ký blueprint
app.register_blueprint(hoc_vien_api, url_prefix="/api")
app.register_blueprint(hocvien_page)

app.register_blueprint(lop_page)
app.register_blueprint(lop_api, url_prefix="/api")

app.register_blueprint(buoi_page)
app.register_blueprint(buoi_api, url_prefix="/api")

app.register_blueprint(diem_danh_page)
app.register_blueprint(diem_danh_api, url_prefix="/api")


app.register_blueprint(giaovien_api,url_prefix="/api")
app.register_blueprint(giaovien_page)

app.register_blueprint(hoc_phi_api, url_prefix="/api")
app.register_blueprint(hoc_phi_page)


app.register_blueprint(banggia_hocphi_page)
app.register_blueprint(banggia_hocphi_api, url_prefix="/api")

app.register_blueprint(dashboard_page)
app.register_blueprint(dashboard_api, url_prefix="/api")

app.register_blueprint(role_page)
app.register_blueprint(role_api, url_prefix="/api")
# =============================
# 🚀 CHẠY SERVER
# =============================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

