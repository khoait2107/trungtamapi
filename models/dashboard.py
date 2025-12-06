from config.database import get_db

class Dashboard:

    @staticmethod
    def get_stats():
        conn = get_db()
        cur = conn.cursor()

        cur.execute("SELECT COUNT(*) FROM HOC_VIEN")
        tong_hv = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM GIAO_VIEN")
        tong_gv = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM LOP_HOC WHERE TrangThai='Dang hoc'")
        lop_hd = cur.fetchone()[0]

        # Chưa có hệ thống điểm danh => cho = 0%
        tile_dd = 0

        return {
            "tong_hocvien": tong_hv,
            "tong_giaovien": tong_gv,
            "lop_hoat_dong": lop_hd,
            "tile_dd": tile_dd
        }


    @staticmethod
    def get_hocvien_by_capdo():
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            SELECT 
    c.CAPDO_ID,
    c.MaCD,
    c.TenCapDo,
    COUNT(l.LOP_ID) AS SoLuongLop
FROM CAP_DO c
LEFT JOIN LOP_HOC l 
    ON l.CAPDO_ID = c.CAPDO_ID
GROUP BY 
    c.CAPDO_ID, c.MaCD, c.TenCapDo
ORDER BY SoLuongLop DESC;
        """)

        rows = cur.fetchall()

        labels = [r[0] for r in rows]
        values = [r[1] for r in rows]

        return { "labels": labels, "values": values }


    @staticmethod
    def get_lich_tuan():
        conn = get_db()
        cur = conn.cursor()

        # Lấy tất cả buổi học + thứ của ca học
        cur.execute("""
            SELECT 
                BH.Buoi_ID,
                BH.LOP_ID,
                CH.Thu
            FROM BUOI_HOC BH
            JOIN LOP_HOC LH ON LH.LOP_ID = BH.LOP_ID
            JOIN CA_HOC_CHUAN CH ON CH.CA_ID = LH.CA_ID
        """)

        rows = cur.fetchall()

        # Biến đếm tổng
        counter = {}

        for row in rows:
            thu_raw = row["Thu"]  # Ví dụ "2,4,6"

            # Tách theo dấu phẩy
            thu_list = [t.strip() for t in thu_raw.split(",")]

            # Ghi nhận từng thứ
            for thu in thu_list:
                counter[thu] = counter.get(thu, 0) + 1

        # Chuyển về dạng list để trả ra
        result = []
        for thu, so in sorted(counter.items()):
            result.append({"thu": thu, "so_buoi": so})

        return result



    @staticmethod
    def get_top_gv():
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
           SELECT GV.TenGV, COUNT(*) AS SoBuoi
FROM BUOI_HOC BH
JOIN LOP_HOC LH ON BH.LOP_ID = LH.LOP_ID
JOIN GIAO_VIEN GV ON LH.GV_ID = GV.GV_ID
GROUP BY GV.GV_ID
ORDER BY SoBuoi DESC
LIMIT 5;

        """)

        rows = cur.fetchall()
        return [{"TenGV": r[0], "SoBuoi": r[1]} for r in rows]
