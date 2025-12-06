from config.database import get_db

class LopHoc:

    @staticmethod
    def get_all():
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT 
                lh.LOP_ID,
                lh.TenLop,
                cd.TenCapDo,
                cd.MaCD,
                ca.Thu,
                ca.GioBatDau,
                ca.GioKetThuc,
                gv.MaGV,
                lh.GhiChu
            FROM LOP_HOC lh
            LEFT JOIN CAP_DO cd ON lh.CAPDO_ID = cd.CAPDO_ID
            LEFT JOIN CA_HOC_CHUAN ca ON lh.CA_ID = ca.CA_ID
            LEFT JOIN GIAO_VIEN gv ON lh.GV_ID = gv.GV_ID
            ORDER BY lh.LOP_ID DESC
        """

        cur.execute(sql)
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]


    @staticmethod
    def get_hocvien(lop_id: int):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT 
                hv.HV_ID,
                hv.HoTen,
                hv.GioiTinh,
                hv.DienThoai,
                dk.NgayVaoHoc,
                dk.TrangThai
            FROM DANG_KY_LOP dk
            JOIN HOC_VIEN hv ON hv.HV_ID = dk.HV_ID
            WHERE dk.LOP_ID = ?
            ORDER BY hv.HoTen
        """

        rows = cur.execute(sql, (lop_id,)).fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]
    
    @staticmethod
    def get_hocvien_chua_co_lop(lop_id):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT HV_ID, HoTen, DienThoai
            FROM HOC_VIEN
            WHERE HV_ID NOT IN (
                SELECT HV_ID 
                FROM DANG_KY_LOP 
                WHERE LOP_ID = ?
            )
            ORDER BY HoTen
        """

        cur.execute(sql, (lop_id,))
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]

        return [dict(zip(cols, r)) for r in rows]


    @staticmethod
    def insert_hocvien(hv_id, lop_id):
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO DANG_KY_LOP (HV_ID, LOP_ID, NgayVaoHoc, TrangThai)
            VALUES (?, ?, DATE('now'), 'Dang hoc')
        """, (hv_id, lop_id))
        conn.commit()

    def remove_hocvien(lop_id, hv_id):
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM DANG_KY_LOP
            WHERE LOP_ID = ? AND HV_ID = ?
        """, (lop_id, hv_id))

        conn.commit()
        conn.close()

    @staticmethod
    def get(lop_id):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT 
                lh.*, 
                ca.Thu, ca.GioBatDau, ca.GioKetThuc,ca.SoBuoi,
                gv.MaGV,
                cd.MaCD
            FROM LOP_HOC lh
            LEFT JOIN CA_HOC_CHUAN ca ON lh.CA_ID = ca.CA_ID
            LEFT JOIN GIAO_VIEN gv ON lh.GV_ID = gv.GV_ID
            LEFT JOIN CAP_DO cd ON lh.CAPDO_ID = cd.CAPDO_ID
            WHERE lh.LOP_ID = ?
        """
        cur.execute(sql, (lop_id,))
        row = cur.fetchone()

        if not row:
            return None

        cols = [c[0] for c in cur.description]
        row = dict(zip(cols, row))

        # 🌟 Format ngày khai giảng từ yyyy-mm-dd → dd/mm/yyyy
        if row.get("NgayKhaiGiang"):
            try:
                y, m, d = row["NgayKhaiGiang"].split("-")
                row["NgayKhaiGiang"] = f"{d}/{m}/{y}"
            except:
                pass  # tránh crash nếu dữ liệu cũ sai định dạng

        return row

        
    
    @staticmethod
    def xoa_lop(lop_id):
        conn = get_db()
        cur = conn.cursor()

        # Xóa học viên đăng ký lớp
        cur.execute("DELETE FROM DANG_KY_LOP WHERE LOP_ID = ?", (lop_id,))

        # Xóa các buổi học thuộc lớp (nếu có)
        cur.execute("DELETE FROM BUOI_HOC WHERE LOP_ID = ?", (lop_id,))

        # Xóa lớp
        cur.execute("DELETE FROM LOP_HOC WHERE LOP_ID = ?", (lop_id,))

        conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def insert(data):
        conn = get_db()
        cur = conn.cursor()

        sql = """
        INSERT INTO LOP_HOC (TenLop, CAPDO_ID, COSO_ID, CA_ID, GV_ID,NgayKhaiGiang, GhiChu)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """

        cur.execute(sql, (
            data["TenLop"],
            data["CAPDO_ID"],
            data["COSO_ID"],
            data["CA_ID"],
            data.get("GV_ID"),  # GV_ID có thể là None
            data["NgayKhaiGiang"],
            data["GhiChu"]
        ))

        conn.commit()
        return cur.lastrowid

    @staticmethod
    def ds_capdo():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT CAPDO_ID,MaCD,TenCapDo FROM CAP_DO ORDER BY ThoiLuongThang")
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]

    @staticmethod
    def ds_coso():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT COSO_ID, TenCoSo FROM CO_SO ORDER BY TenCoSo")
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]

    @staticmethod
    def ds_ca():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT CA_ID, Thu, GioBatDau, GioKetThuc FROM CA_HOC_CHUAN")
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]

    @staticmethod
    def ds_gv():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT GV_ID, MaGV, TenGV FROM GIAO_VIEN WHERE TrangThai='DANG_DAY'")
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]

    @staticmethod
    def get_buoi_by_lop(lop_id):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT Buoi_ID, NgayHoc
            FROM BUOI_HOC
            WHERE LOP_ID = ?
            ORDER BY NgayHoc DESC
        """
        
        cur.execute(sql, (lop_id,))
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]

    @staticmethod
    def lop_chua_co_gv():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                lh.LOP_ID,
                lh.TenLop,
                lh.CA_ID,      -- đảm bảo luôn có CA_ID
                cd.MaCD
            FROM LOP_HOC lh
            LEFT JOIN CAP_DO cd ON lh.CAPDO_ID = cd.CAPDO_ID
            WHERE lh.GV_ID IS NULL
            ORDER BY lh.LOP_ID DESC
        """)
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]

    
    @staticmethod
    def phan_cong_giao_vien(gv_id, lop_id):
        conn = get_db()
        cur = conn.cursor()

        # 1. Lấy mã giáo viên (MaGV)
        cur.execute("SELECT MaGV FROM GIAO_VIEN WHERE GV_ID = ?", (gv_id,))
        row = cur.fetchone()
        if not row:
            return {"status": "error", "message": "Không tìm thấy giáo viên!"}

        ma_gv = row["MaGV"]

        # 2. Lấy TenLop hiện tại
        cur.execute("SELECT TenLop FROM LOP_HOC WHERE LOP_ID = ?", (lop_id,))
        row2 = cur.fetchone()
        if not row2:
            return {"status": "error", "message": "Không tìm thấy lớp học!"}

        ten_lop_old = row2["TenLop"] or ""

        # 3. Ghép MaGV vào TenLop
        # Nếu TenLop đã có GV cũ → loại bỏ để tránh trùng
        parts = ten_lop_old.split("_")
        # Nếu phần cuối có dạng GVxx thì bỏ đi
        if parts[-1].startswith("GV"):
            parts = parts[:-1]

        ten_lop_new = "_".join(parts) + f"_{ma_gv}"

        # 4. Update LOP_HOC
        cur.execute("""
            UPDATE LOP_HOC
            SET GV_ID = ?, TenLop = ?
            WHERE LOP_ID = ?
        """, (gv_id, ten_lop_new, lop_id))

        conn.commit()
        return {"status": "success", "TenLop_moi": ten_lop_new}


    @staticmethod
    def thay_giao_vien(lop_id, gv_moi):
        conn = get_db()
        cur = conn.cursor()

        # Lấy GV cũ
        cur.execute("SELECT GV_ID, CAPDO_ID, CA_ID FROM LOP_HOC WHERE LOP_ID = ?", (lop_id,))
        row = cur.fetchone()
        gv_cu = row["GV_ID"]
        capdo_id = row["CAPDO_ID"]
        ca_id = row["CA_ID"]

        # Lấy mã cấp độ
        cur.execute("SELECT MaCD FROM CAP_DO WHERE CAPDO_ID = ?", (capdo_id,))
        capdo = cur.fetchone()["MaCD"]

        # Lấy thông tin ca học
        cur.execute("""
            SELECT Thu, GioBatDau, GioKetThuc 
            FROM CA_HOC_CHUAN 
            WHERE CA_ID = ?
        """, (ca_id,))
        ca = cur.fetchone()

        thu = ca["Thu"]
        batdau = ca["GioBatDau"]
        ketthuc = ca["GioKetThuc"]

        # Lấy mã giáo viên mới
        cur.execute("SELECT MaGV FROM GIAO_VIEN WHERE GV_ID = ?", (gv_moi,))
        ma_gv = cur.fetchone()["MaGV"]

        # Tạo TenLop mới
        tenlop_moi = f"{capdo}_{thu}_{batdau}_{ma_gv}"

        # Lưu lịch sử
        cur.execute("""
            INSERT INTO LICH_SU_GIAOVIEN (LOP_ID, GV_CU, GV_MOI, NGAY_THAY)
            VALUES (?, ?, ?, datetime('now','localtime'))
        """, (lop_id, gv_cu, gv_moi))

        # Cập nhật GV + TenLop
        cur.execute("""
            UPDATE LOP_HOC
            SET GV_ID = ?, TenLop = ?
            WHERE LOP_ID = ?
        """, (gv_moi, tenlop_moi, lop_id))

        conn.commit()
        return True


    @staticmethod
    def get_lop_dang_day():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                lh.LOP_ID,
                lh.TenLop,
                ca.Thu,
                ca.GioBatDau,
                ca.GioKetThuc,
                gv.MaGV,
                gv.GV_ID
            FROM LOP_HOC lh
            LEFT JOIN CA_HOC_CHUAN ca ON lh.CA_ID = ca.CA_ID
            LEFT JOIN GIAO_VIEN gv ON lh.GV_ID = gv.GV_ID
            ORDER BY lh.LOP_ID DESC
        """)
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]
    @staticmethod
    def lich_su_gv(lop_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                ls.*,
                gv1.TenGV AS TenGVCu,
                gv2.TenGV AS TenGVMoi
            FROM LICH_SU_GIAOVIEN ls
            LEFT JOIN GIAO_VIEN gv1 ON ls.GV_CU = gv1.GV_ID
            LEFT JOIN GIAO_VIEN gv2 ON ls.GV_MOI = gv2.GV_ID
            WHERE ls.LOP_ID = ?
            ORDER BY ls.NGAY_THAY DESC
        """, (lop_id,))
        
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]
    @staticmethod
    def get_chi_tiet(lop_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                lh.*,
                cd.MaCD,
                cs.TenCoSo,
                ca.Thu,
                ca.GioBatDau,
                ca.GioKetThuc,
                gv.MaGV,
                gv.TenGV,
                (
                    SELECT COUNT(*) 
                    FROM DANG_KY_LOP dk 
                    WHERE dk.LOP_ID = lh.LOP_ID
                ) AS SiSo
            FROM LOP_HOC lh
            LEFT JOIN CAP_DO cd ON lh.CAPDO_ID = cd.CAPDO_ID
            LEFT JOIN CO_SO cs ON lh.CS_ID = cs.CS_ID
            LEFT JOIN CA_HOC_CHUAN ca ON lh.CA_ID = ca.CA_ID
            LEFT JOIN GIAO_VIEN gv ON lh.GV_ID = gv.GV_ID
            WHERE lh.LOP_ID = ?
        """, (lop_id,))
        row = cur.fetchone()

        if not row:
            return None

        cols = [c[0] for c in cur.description]
        return dict(zip(cols, row))

    @staticmethod
    def get_thong_tin_lich(lop_id):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT lh.LOP_ID, lh.TenLop,
                ca.Thu, ca.GioBatDau, ca.GioKetThuc,
                ca.SoBuoi
            FROM LOP_HOC lh
            LEFT JOIN CA_HOC_CHUAN ca ON lh.CA_ID = ca.CA_ID
            WHERE lh.LOP_ID = ?
        """

        cur.execute(sql, (lop_id,))
        r = cur.fetchone()
        if not r:
            return None

        cols = [c[0] for c in cur.description]
        return dict(zip(cols, r))
    @staticmethod
    def giao_vien_bi_trung_ca(gv_id, lop_id):
        """
        Kiểm tra giáo viên đã dạy lớp khác cùng CA_ID chưa.
        Nếu đã dạy rồi => trùng ca.
        """
        conn = get_db()
        cur = conn.cursor()

        # Lấy CA_ID của lớp cần phân công
        cur.execute("SELECT CA_ID FROM LOP_HOC WHERE LOP_ID = ?", (lop_id,))
        row = cur.fetchone()
        if not row:
            return False  # không tìm thấy lớp, thôi cho qua

        ca_id = row["CA_ID"]

        # Tìm lớp khác (hoặc kể cả chính lớp này) mà GV này đã dạy trong cùng CA_ID
        cur.execute("""
            SELECT COUNT(*) AS total
            FROM LOP_HOC
            WHERE GV_ID = ?
              AND CA_ID = ?
        """, (gv_id, ca_id))

        row = cur.fetchone()
        return row["total"] > 0
    
    @staticmethod
    def dem_giao_vien():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) AS total FROM GIAO_VIEN")
        return cur.fetchone()["total"]

    @staticmethod
    def dem_hoc_vien():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) AS total FROM HOC_VIEN")
        return cur.fetchone()["total"]
    @staticmethod
    def get_siso(lop_id):
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            SELECT COUNT(*)
            FROM DANG_KY_LOP
            WHERE LOP_ID = ? AND TrangThai = 'Dang hoc'
        """, (lop_id,))

        return cur.fetchone()[0]


    @staticmethod
    def hocvien_ton_tai_trong_lop(lop_id, hv_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT 1 FROM DANG_KY_LOP WHERE HV_ID = ? AND LOP_ID = ?
        """, (hv_id, lop_id))
        return cur.fetchone() is not None



