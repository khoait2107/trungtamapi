from database import get_db

class DangKyLopModel:

    @staticmethod
    def add(hv_id, lop_id, ngay, ghi_chu):
        db = get_db()
        c = db.cursor()

        sql = """
            INSERT INTO DANG_KY_LOP (HV_ID, LOP_ID, NgayVaoHoc, GhiChu, TrangThai)
            VALUES (?, ?, ?, ?, 'DangHoc')
        """

        c.execute(sql, (hv_id, lop_id, ngay, ghi_chu))
        db.commit()
