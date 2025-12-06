from config.database import get_db

class HocVien:

    @staticmethod
    def get(hv_id: int):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM HOC_VIEN WHERE HV_ID = ?", (hv_id,))
        row = cur.fetchone()
        return dict(row) if row else None
    

    @staticmethod
    def get_all():
        db = get_db()
        cur = db.cursor()

        sql = """
            SELECT HV_ID, HoTen, GioiTinh, NgaySinh, DiaChi, DienThoai,
                   Truong, LopChinhQuy, CoSo, NgayBatDau, CheDoGiamGia, TrangThai
            FROM HOC_VIEN
            ORDER BY HV_ID DESC
        """

        cur.execute(sql)
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]


    @staticmethod
    def get_all_with_lop():
        db = get_db()
        cur = db.cursor()

        sql = """
           SELECT 
                hv.HV_ID,
                hv.HoTen,
                hv.DienThoai,
                hv.DiaChi,
                hv.NgaySinh,
                hv.CheDoGiamGia,
                hv.LopChinhQuy,
                hv.truong,
                lh.LOP_ID,
                ca.Thu,
                ca.SoBuoi AS BuoiTrongTuan,
                ca.GioBatDau,
                ca.GioKetThuc,
                gv.MaGV AS GiaoVien,
                cd.MaCD,
                cs.TenCoSo
            FROM HOC_VIEN hv
            LEFT JOIN DANG_KY_LOP dk   ON hv.HV_ID = dk.HV_ID
            LEFT JOIN LOP_HOC lh       ON dk.LOP_ID = lh.LOP_ID
            LEFT JOIN CA_HOC_CHUAN ca  ON lh.CA_ID = ca.CA_ID
            LEFT JOIN GIAO_VIEN gv     ON lh.GV_ID = gv.GV_ID
            LEFT JOIN CAP_DO cd        ON lh.CAPDO_ID = cd.CAPDO_ID
            LEFT JOIN CO_SO cs         ON LH.COSO_ID = cs.COSO_ID
            ORDER BY hv.HV_ID DESC
        """

        cur.execute(sql)
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]


    @staticmethod
    def get_lop_by_hocvien(hv_id):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT 
                lh.LOP_ID,
                lh.TenLop,
                cd.TenCapDo,
                ca.Thu,
                ca.GioBatDau,
                ca.GioKetThuc,
                ca.SoBuoi,
                gv.MaGV AS GiaoVien,
                cs.TenCoSo
            FROM DANG_KY_LOP dk
            JOIN LOP_HOC lh ON dk.LOP_ID = lh.LOP_ID
            LEFT JOIN CAP_DO cd ON lh.CAPDO_ID = cd.CAPDO_ID
            LEFT JOIN CA_HOC_CHUAN ca ON lh.CA_ID = ca.CA_ID
            LEFT JOIN GIAO_VIEN gv ON lh.GV_ID = gv.GV_ID
            LEFT JOIN CO_SO cs ON lh.COSO_ID = cs.COSO_ID
            WHERE dk.HV_ID = ?
            ORDER BY lh.LOP_ID DESC
        """

        cur.execute(sql, (hv_id,))
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]




    @staticmethod
    def get_hocphi(hv_id):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT 
                NgayDong,
                TongTien,
                SoBuoi,
                SoTuan,
                GhiChu
            FROM DONG_HOC_PHI
            WHERE HV_ID = ?
            ORDER BY NgayDong DESC
        """

        cur.execute(sql, (hv_id,))
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]


    @staticmethod
    def ds_lop_chuaxep():
        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT lh.LOP_ID, ca.Thu, ca.GioBatDau, ca.GioKetThuc, 
                   gv.MaGV, cd.MaCD
            FROM LOP_HOC lh
            LEFT JOIN CA_HOC_CHUAN ca ON lh.CA_ID = ca.CA_ID
            LEFT JOIN GIAO_VIEN gv ON lh.GV_ID = gv.GV_ID
            LEFT JOIN CAP_DO cd ON lh.CAPDO_ID = cd.CAPDO_ID
            ORDER BY lh.LOP_ID DESC
        """

        rows = cur.execute(sql).fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]


    @staticmethod
    def xep_lop(hv_id, lop_id):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            INSERT INTO DANG_KY_LOP (HV_ID, LOP_ID, NgayVaoHoc, TrangThai)
            VALUES (?, ?, DATE('now'), 'Đang học')
        """

        cur.execute(sql, (hv_id, lop_id))
        conn.commit()


    @staticmethod
    def add_hocvien(data):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            INSERT INTO HOC_VIEN 
            (HoTen, NgaySinh, GioiTinh, DienThoai, DiaChi, Truong, 
             LopChinhQuy,NgayBatDau, CheDoGiamGia, TrangThai)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        params = (
            data.get("HoTen"),
            data.get("NgaySinh"),
            data.get("GioiTinh"),
            data.get("DienThoai"),
            data.get("DiaChi"),
            data.get("Truong"),
            data.get("LopChinhQuy"),
            data.get("NgayBatDau"),
            data.get("CheDoGiamGia"),
            data.get("TrangThai")
        )

        cur.execute(sql, params)
        conn.commit()

        return cur.lastrowid  # trả về mã HV mới
    
    @staticmethod
    def get_by_lop(lop_id):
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

        cur.execute(sql, (lop_id,))
        rows = cur.fetchall()

        columns = [col[0] for col in cur.description]
        return [dict(zip(columns, row)) for row in rows]

    @staticmethod
    def update(hv_id, data):
        conn = get_db()
        cur = conn.cursor()

        sql = """
            UPDATE HOC_VIEN SET
                HoTen = ?, 
                NgaySinh = ?, 
                GioiTinh = ?, 
                DienThoai = ?, 
                DiaChi = ?, 
                Truong = ?, 
                LopChinhQuy = ?, 
                CoSo = ?, 
                NgayBatDau = ?, 
                CheDoGiamGia = ?, 
                TinhTrang = ?
            WHERE HV_ID = ?
        """

        params = (
            data.get("HoTen"),
            data.get("NgaySinh"),
            data.get("GioiTinh"),
            data.get("DienThoai"),
            data.get("DiaChi"),
            data.get("Truong"),
            data.get("LopChinhQuy"),
            data.get("CoSo"),
            data.get("NgayBatDau"),
            data.get("CheDoGiamGia"),
            data.get("TinhTrang"),
            hv_id
        )

        cur.execute(sql, params)
        conn.commit()
        return True
    
    @staticmethod
    def search_by_keyword(kw):
        kw_like = f"%{kw}%"

        conn = get_db()
        cur = conn.cursor()

        sql = """
            SELECT *
            FROM HOC_VIEN
            WHERE HoTen LIKE ? OR DienThoai LIKE ?
            ORDER BY HoTen
        """

        cur.execute(sql, (kw_like, kw_like))
        row = cur.fetchone()

        return dict(row) if row else None
