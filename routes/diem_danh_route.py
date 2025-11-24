# routes/diem_danh_route.py

from flask import Blueprint, jsonify,request,render_template
from controllers.lop_controller import LopController
from controllers.diem_danh_controller import DiemDanhController
from controllers.buoi_hoc_controller import BuoiHocController
from datetime import datetime
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from flask import send_file
import io
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

diem_danh_api = Blueprint("diem_danh_api", __name__)
diem_danh_page= Blueprint("diem_danh_page",__name__)

### API
@diem_danh_api.route("/diemdanh/buoi/<int:buoi_id>", methods=["GET"])
def diem_danh_buoi(buoi_id):
    return jsonify(DiemDanhController.diem_danh_buoi(buoi_id))


@diem_danh_api.route("/diemdanh/hocvien/<int:hv_id>", methods=["GET"])
def thong_ke_hoc_vien(hv_id):
    return jsonify(DiemDanhController.thong_ke_hoc_vien(hv_id))

@diem_danh_api.route("/diem-danh/buoi/<int:buoi_id>")
def api_diem_danh_theo_buoi(buoi_id):
    return jsonify(DiemDanhController.get_by_buoi(buoi_id))

##### PAGE

@diem_danh_page.route("/diem-danh/tong-hop")
def page_diem_danh_loc():
    # Lấy danh sách lớp cho dropdown
    ds_lop = LopController.list_lop()

    # Lấy query params
    lop_id = request.args.get("lop_id", type=int)
    from_date = request.args.get("from_date")
    to_date = request.args.get("to_date")

    ds_hocvien = []
    ds_buoi = []
    dd_map = {}

    if lop_id:
        # 1. Load học viên của lớp
        ds_hocvien = LopController.hocvien_trong_lop(lop_id)

        # 2. Load tất cả buổi của lớp
        ds_buoi_raw = LopController.buoi_cua_lop(lop_id)

        # 3. Lọc theo ngày
        if from_date:
            ds_buoi_raw = [b for b in ds_buoi_raw if b["NgayHoc"] >= from_date]
        if to_date:
            ds_buoi_raw = [b for b in ds_buoi_raw if b["NgayHoc"] <= to_date]

        # 4. Sắp xếp tăng dần
        ds_buoi = sorted(ds_buoi_raw, key=lambda x: x["NgayHoc"])

        # 5. Format ngày + tính thứ (chuẩn VN)
        thu_map = ["Thứ 2","Thứ 3","Thứ 4","Thứ 5","Thứ 6","Thứ 7","Chủ nhật"]

        for b in ds_buoi:
            d = datetime.strptime(b["NgayHoc"], "%Y-%m-%d")
            b["NgayDDMMYYYY"] = d.strftime("%d/%m/%Y")
            b["Thu"] = thu_map[d.weekday()]

            # Load điểm danh của từng buổi
            dd_list = DiemDanhController.get_by_buoi(b["Buoi_ID"])
            dd_map[b["Buoi_ID"]] = { r["HV_ID"]: r["TrangThai"] for r in dd_list }

    # Render HTML
    return render_template(
        "diemdanh/tonghop_loc.html",
        ds_lop=ds_lop,
        lop_id=lop_id,
        ds_hocvien=ds_hocvien,
        ds_buoi=ds_buoi,
        dd=dd_map,
        from_date=from_date,
        to_date=to_date
    )

@diem_danh_page.route("/diem-danh/export-excel")
def export_excel():
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    from flask import send_file
    import io

    lop_id = request.args.get("lop_id", type=int)
    from_date = request.args.get("from_date")
    to_date = request.args.get("to_date")

    if not lop_id:
        return "Thiếu lop_id", 400

    # Lấy dữ liệu lớp + học viên + buổi học
    ds_hocvien = LopController.hocvien_trong_lop(lop_id)
    ds_buoi_raw = LopController.buoi_cua_lop(lop_id)

    # Lọc theo ngày
    if from_date:
        ds_buoi_raw = [b for b in ds_buoi_raw if b["NgayHoc"] >= from_date]
    if to_date:
        ds_buoi_raw = [b for b in ds_buoi_raw if b["NgayHoc"] <= to_date]

    # Sắp xếp + giới hạn 15 buổi
    ds_buoi = sorted(ds_buoi_raw, key=lambda x: x["NgayHoc"])[:15]

    # Map điểm danh
    dd_map = {}
    for b in ds_buoi:
        dd = DiemDanhController.get_by_buoi(b["Buoi_ID"])
        dd_map[b["Buoi_ID"]] = {r["HV_ID"]: r["TrangThai"] for r in dd}

    # Tạo workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "DiemDanh"

    # ===== TIÊU ĐỀ =====
    num_cols = 4 + len(ds_buoi)  # 4 cột thông tin + ngày
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=num_cols)
    title_cell = ws.cell(row=1, column=1)
    title_cell.value = "DANH SÁCH ĐIỂM DANH"
    title_cell.font = Font(name="UTM Avo", size=16, bold=True)
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 32

    # ===== HEADER =====
    headers = ["Họ Tên", "BĐ", "SĐT", "NS"]
    for b in ds_buoi:
        d = datetime.strptime(b["NgayHoc"], "%Y-%m-%d")
        headers.append(d.strftime("%d/%m"))

    ws.append(headers)

    header_fill = PatternFill(fill_type="solid", fgColor="4F81BD")
    thin = Side(border_style="thin", color="000000")

    for col in range(1, len(headers) + 1):
        c = ws.cell(row=2, column=col)
        c.font = Font(name="UTM Avo", bold=True, color="FFFFFF")
        c.fill = header_fill
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = Border(left=thin, right=thin, top=thin, bottom=thin)

    # ===== DỮ LIỆU =====
    row_idx = 3
    for hv in ds_hocvien:
        row = [
            hv["HoTen"],
            hv.get("NgayBatDau", "")[:5] if hv.get("NgayBatDau") else "",
            hv.get("DienThoai", ""),
            hv.get("NgaySinh", "")[:5] if hv.get("NgaySinh") else "",
        ]

        for b in ds_buoi:
            tt = dd_map[b["Buoi_ID"]].get(hv["HV_ID"])
            row.append("X" if tt == "Có mặt" else "V")

        ws.append(row)

        # Style từng ô dữ liệu
        for col in range(1, len(row) + 1):
            c = ws.cell(row=row_idx, column=col)
            c.font = Font(name="UTM Avo", size=11)

            if col == 1:
                # Cột Họ Tên → căn trái
                c.alignment = Alignment(horizontal="left", vertical="center")
            else:
                # Các cột khác → căn giữa
                c.alignment = Alignment(horizontal="center", vertical="center")

            c.border = Border(left=thin, right=thin, top=thin, bottom=thin)

        row_idx += 1

    # ===== AUTO FIT COLUMN WIDTH (UTM AVO OPTIMIZED) =====
    # ===== AUTO FIT COLUMN WIDTH (TỐI ƯU CHO FONT UTM AVO) =====
    for col in ws.columns:
        col_idx = col[0].column
        col_letter = get_column_letter(col_idx)

    # CỘT HỌ TÊN – fixed đẹp nhất là 26
        if col_idx == 1:
            ws.column_dimensions[col_letter].width = 26
            continue
        
        # CỘT BĐ, NS (dd/mm)
        if col_idx in (2, 4):
            ws.column_dimensions[col_letter].width = 10
            continue

        # CỘT SĐT
        if col_idx == 3:
            ws.column_dimensions[col_letter].width = 14
            continue

        # CÁC CỘT NGÀY (dd/mm hoặc X/V)
        ws.column_dimensions[col_letter].width = 8.5




    # ===== SETUP A4 LANDSCAPE =====
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0

    # Xuất file
    stream = io.BytesIO()
    wb.save(stream)
    stream.seek(0)

    return send_file(
        stream,
        as_attachment=True,
        download_name="BangDiemDanh.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

@diem_danh_page.route("/diemdanh/multi/<ngay>")
def diemdanh_multi(ngay):
    # Lấy danh sách buổi học theo ngày
    ds_buoi = BuoiHocController.get_buoi_theo_ngay(ngay)

    # Lấy danh sách lớp trong ngày
    ds_lop = []
    ds_diemdanh = {}

    for b in ds_buoi:
        lop_id = b["LOP_ID"]

        # Load thông tin lớp
        lop_info = LopController.get_lop(lop_id)
        ds_lop.append({
            "LOP_ID": lop_id,
            "TenLop": lop_info["TenLop"],
            "Thu": lop_info["Thu"],
            "GioBatDau": lop_info["GioBatDau"],
            "GioKetThuc": lop_info["GioKetThuc"],
            "Buoi_ID": b["Buoi_ID"]
        })

        # Load học viên
        ds_hv = LopController.hocvien_trong_lop(lop_id)

        # Load điểm danh của buổi
        ds_dd = DiemDanhController.get_by_buoi(b["Buoi_ID"])
        dd_map = {r["HV_ID"]: r["TrangThai"] for r in ds_dd}

        ds_diemdanh[lop_id] = {
            "hocvien": ds_hv,
            "dd": dd_map
        }

    return render_template(
        "diemdanh/diemdanh_multi.html",
        ngay=ngay,
        ds_lop=ds_lop,
        ds_diemdanh=ds_diemdanh
    )

@diem_danh_page.route("/quan-ly-diem-danh", methods=["GET"])
def quan_ly_diem_danh():

    # Lấy DS lớp cho dropdown
    ds_lop = LopController.list_lop()

    # Lấy params lọc
    lop_id = request.args.get("lop_id")
    from_date = request.args.get("from_date")
    to_date = request.args.get("to_date")

    # Nếu chưa chọn gì => chỉ hiện form
    if not lop_id or not from_date or not to_date:
        return render_template(
            "diemdanh/quan_ly_buoi.html",
            ds_lop=ds_lop,
            ds_buoi=[],
            lop_id=lop_id,
            from_date=from_date,
            to_date=to_date
        )

    # Lọc buổi học
    ds_buoi = BuoiHocController.get_by_lop_and_range(lop_id, from_date, to_date)

    # Lấy thống kê từng buổi
    for b in ds_buoi:
        stats = DiemDanhController.count_by_buoi(b["Buoi_ID"])
        b["SoCoMat"] = stats["SoCoMat"]
        b["SoVang"] = stats["SoVang"]

    return render_template(
        "diemdanh/quan_ly_buoi.html",
        ds_lop=ds_lop,
        ds_buoi=ds_buoi,
        lop_id=lop_id,
        from_date=from_date,
        to_date=to_date
    )

