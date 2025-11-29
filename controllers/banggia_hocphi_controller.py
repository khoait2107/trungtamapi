from models.banggia_hocphi import BangGiaHocPhi

class BangGiaHocPhiController:

    @staticmethod
    def get_all():
        return BangGiaHocPhi.get_all()

    @staticmethod
    def add(data):
        BangGiaHocPhi.add(data)
        return {"status": "success", "message": "Thêm bảng giá thành công"}

    @staticmethod
    def update(hp_id, data):
        BangGiaHocPhi.update(hp_id, data)
        return {"status": "success", "message": "Cập nhật thành công"}

    @staticmethod
    def delete(hp_id):
        BangGiaHocPhi.delete(hp_id)
        return {"status": "success", "message": "Đã xóa bảng giá"}
