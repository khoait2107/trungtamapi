from datetime import datetime, timedelta


@staticmethod
def tinh_ngay_ket_thuc(ngay_bat_dau, thu_hoc, tong_buoi):
    """
    ngay_bat_dau: 'YYYY-MM-DD'
    thu_hoc: list các thứ học trong tuần dạng [2,4,6] (2 = T2, 8 = CN, ... tùy bạn quy ước)
    tong_buoi: số buổi cần học
    """

    # Nếu không có buổi nào hoặc thu_hoc rỗng → trả luôn ngày bắt đầu
    if not tong_buoi or tong_buoi <= 0:
        return ngay_bat_dau

    # Ép kiểu an toàn
    try:
        start = datetime.strptime(ngay_bat_dau, "%Y-%m-%d")
    except Exception:
        # nếu ngày vào sai format → dùng hôm nay làm fallback
        start = datetime.today()

    # Nếu không có thông tin thứ học → giả định mỗi ngày học 1 buổi
    if not thu_hoc:
        end = start + timedelta(days=tong_buoi - 1)
        return end.strftime("%Y-%m-%d")

    # Ép thu_hoc về int, bỏ những giá trị lỗi
    thu_clean = []
    for t in thu_hoc:
        try:
            thu_clean.append(int(t))
        except:
            continue

    if not thu_clean:
        end = start + timedelta(days=tong_buoi - 1)
        return end.strftime("%Y-%m-%d")

    # Map sang weekday() của Python (0=Mon,...,6=Sun)
    thu_py = [(t - 2) % 7 for t in thu_clean]

    buoi_dem = 0
    ngay = start

    # Giới hạn số ngày lặp tối đa để tránh overflow (ví dụ: 10 năm)
    max_loop_days = tong_buoi * 7 + 365  # dư dả

    for _ in range(max_loop_days):
        if ngay.weekday() in thu_py:
            buoi_dem += 1
            if buoi_dem == tong_buoi:
                return ngay.strftime("%Y-%m-%d")
        ngay += timedelta(days=1)

    # fallback nếu lỡ có bug logic
    return ngay.strftime("%Y-%m-%d")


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
