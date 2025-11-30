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
            SELECT CAPDO.MaCD, COUNT(*)
            FROM HOC_VIEN HV
            JOIN CAPDO ON HV.CAPDO_ID = CAPDO.ID
            GROUP BY CAPDO.MaCD
        """)

        rows = cur.fetchall()

        labels = [r[0] for r in rows]
        values = [r[1] for r in rows]

        return { "labels": labels, "values": values }


    @staticmethod
    def get_lich_tuan():
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            SELECT Thu, COUNT(*) 
            FROM BUOI_HOC 
            GROUP BY Thu 
            ORDER BY Thu
        """)

        data = []
        for thu, so in cur.fetchall():
            data.append({ "thu": thu, "so_buoi": so })

        return data


    @staticmethod
    def get_top_gv():
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            SELECT GV.TenGV, COUNT(*) AS SoBuoi
            FROM BUOI_HOC BH
            JOIN GIAO_VIEN GV ON BH.GV_ID = GV.GV_ID
            GROUP BY BH.GV_ID
            ORDER BY SoBuoi DESC
            LIMIT 5
        """)

        rows = cur.fetchall()
        return [{"TenGV": r[0], "SoBuoi": r[1]} for r in rows]
