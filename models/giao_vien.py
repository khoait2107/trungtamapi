from config.database import get_db

class GiaoVien:

    @staticmethod
    def get_all():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT GV_ID, MaGV,TenGV, DienThoai, DiaChi, GioiTinh, ChuyenMon, GhiChu, TrangThai
            FROM GIAO_VIEN
            ORDER BY TenGV
        """)
        rows = cur.fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def get_by_id(gv_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM GIAO_VIEN WHERE GV_ID = ?", (gv_id,))
        row = cur.fetchone()
        return dict(row) if row else None  # chỉ 1 dòng duy nhất

    @staticmethod
    def delete(gv_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("DELETE FROM GIAO_VIEN WHERE GV_ID = ?", (gv_id,))
        conn.commit()
        return True
    @staticmethod
    def create(form):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            INSERT INTO GIAO_VIEN (MaGV, TenGV, GioiTinh, DienThoai, DiaChi, ChuyenMon, GhiChu, TrangThai)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """

        params = (
            form.get("MaGV"),
            form.get("TenGV"),
            form.get("GioiTinh"),
            form.get("DienThoai"),
            form.get("DiaChi"),
            form.get("ChuyenMon"),
            form.get("GhiChu"),
            form.get("TrangThai")  # Mặc định trạng thái là 1 (hoạt động)
        )

        cur.execute(sql, params)
        conn.commit()
        return cur.lastrowid  # Trả về ID của giáo viên mới tạo
    @staticmethod
    def update(gv_id, data):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            UPDATE GIAO_VIEN SET
                TenGV = ?,
                GioiTinh = ?,
                DienThoai = ?,
                DiaChi = ?,
                ChuyenMon = ?,
                GhiChu = ?,
                TrangThai = ?
            WHERE GV_ID = ?
        """

        params = (
            data.get("TenGV"),
            data.get("GioiTinh"),
            data.get("DienThoai"),
            data.get("DiaChi"),
            data.get("ChuyenMon"),
            data.get("GhiChu"),
            data.get("TrangThai"),
            gv_id
        )

        cur.execute(sql, params)
        conn.commit()
        return True
    @staticmethod
    def count_lop(gv_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT COUNT(*) AS total
            FROM LOP_HOC
            WHERE GV_ID = ?
        """, (gv_id,))
        row = cur.fetchone()
        return row["total"]

    @staticmethod
    def count_buoi_thang(gv_id, month, year):
        conn = get_db()
        cur = conn.cursor()

        ym = f"{year}-{month:02d}"  # dạng YYYY-MM

        cur.execute("""
            SELECT SUM(dkl.SoBuoi) AS total
            FROM DANG_KY_LOP dkl
            JOIN LOP_HOC l ON dkl.LOP_ID = l.LOP_ID
            WHERE l.GV_ID = ?
            AND substr(dkl.NgayKhaiGiang,1,7) <= ?
            AND substr(dkl.NgayKetThuc,1,7) >= ?
        """, (gv_id, ym, ym))

        row = cur.fetchone()
        total = row["total"]
        return total if total is not None else 0



    @staticmethod
    def get_lop_dang_day(gv_id):
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            SELECT 
                l.LOP_ID,
                l.TenLop,
                c.Thu,
                c.GioBatDau,
                c.GioKetThuc,
                cd.MaCD AS CapDo,
                (
                    SELECT COUNT(*) 
                    FROM DANG_KY_LOP dkl 
                    WHERE dkl.LOP_ID = l.LOP_ID
                ) AS SoHocVien
            FROM LOP_HOC l
            JOIN CA_HOC_CHUAN c ON l.CA_ID = c.CA_ID
            JOIN CAP_DO cd ON l.CAPDO_ID = cd.CAPDO_ID
            WHERE l.GV_ID = ?
            ORDER BY l.LOP_ID;
        """, (gv_id,))

        return [dict(r) for r in cur.fetchall()]

    @staticmethod
    def get_lich_tuan(gv_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                lh.LOP_ID,
                lh.TenLop,
                cd.TenCapDo,
                ca.Thu,
                ca.GioBatDau,
                ca.GioKetThuc
            FROM LOP_HOC lh
            LEFT JOIN CA_HOC_CHUAN ca ON lh.CA_ID = ca.CA_ID
            LEFT JOIN CAP_DO cd ON lh.CAPDO_ID = cd.CAPDO_ID
            WHERE lh.GV_ID = ?
            ORDER BY ca.Thu, ca.GioBatDau
        """, (gv_id,))
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]
    @staticmethod
    def giao_vien_chua_phan_cong():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT gv.*
            FROM GIAO_VIEN gv
            LEFT JOIN LOP_HOC lh ON gv.GV_ID = lh.GV_ID
            WHERE lh.GV_ID IS NULL
            ORDER BY gv.TenGV
        """)
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]

    @staticmethod
    def giao_vien_kha_dung_theo_ca(ca_id):
        """
        Danh sách giáo viên KHÔNG dạy lớp nào trong cùng CA_ID
        => rảnh ca này, có thể phân công thêm.
        """
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            SELECT gv.*
            FROM GIAO_VIEN gv
            WHERE gv.GV_ID NOT IN (
                SELECT DISTINCT lh.GV_ID
                FROM LOP_HOC lh
                WHERE lh.CA_ID = ?
                  AND lh.GV_ID IS NOT NULL
            )
            ORDER BY gv.TenGV
        """, (ca_id,))

        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]





