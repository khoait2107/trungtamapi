from datetime import datetime, timedelta


def tinh_ngay_ket_thuc(ngay_bat_dau, thu_hoc, tong_buoi):
    """
    ngay_bat_dau: 'YYYY-MM-DD'
    thu_hoc: list[int]  ví dụ [2,4,6]
    tong_buoi: tổng số buổi cần học
    """
    start = datetime.strptime(ngay_bat_dau, "%Y-%m-%d")

    dem_buoi = 0
    current = start

    thu_set = set(thu_hoc)

    while dem_buoi < tong_buoi:
        if current.isoweekday() in thu_set:
            dem_buoi += 1
        current += timedelta(days=1)

    # Sau vòng while, current đang là ngày SAU buổi cuối
    ket_thuc = current - timedelta(days=1)
    return ket_thuc.strftime("%Y-%m-%d")

def tao_lich_hoc(ngay_bat_dau, thu_hoc, tong_buoi, buoi_da_hoc):
    """
    ngay_bat_dau: '2025-11-28'
    thu_hoc: [3, 5]   # Thứ 3 – Thứ 5
    tong_buoi: 16
    buoi_da_hoc: 12
    """

    if not ngay_bat_dau:
        return []  # hoặc return [{"Error": "Chưa có ngày bắt đầu học"}]

    start = datetime.strptime(ngay_bat_dau, "%Y-%m-%d")


    # Python weekday: Mon=0 → Sun=6
    thu_py = [(t - 2) % 7 for t in thu_hoc]

    lich = []
    ngay = start
    dem = 0

    while dem < tong_buoi:
        if ngay.weekday() in thu_py:
            dem += 1

            lich.append({
                "Buoi": dem,
                "Ngay": ngay.strftime("%Y-%m-%d"),
                "Thu": ngay.weekday(),
                "ThuText": thu_text(ngay.weekday()),
                "TrangThai": "DA_HOC" if dem <= buoi_da_hoc else "CHUA_HOC"
            })

        ngay += timedelta(days=1)

    return lich


def thu_text(py_weekday):
    mapping = {
        0: "Thứ 2",
        1: "Thứ 3",
        2: "Thứ 4",
        3: "Thứ 5",
        4: "Thứ 6",
        5: "Thứ 7",
        6: "Chủ nhật",
    }
    return mapping.get(py_weekday, "")
