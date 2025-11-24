from models.diem_danh import DiemDanh

class DiemDanhController:

    @staticmethod
    def save(buoi_id, data_dict):
        return DiemDanh.save(buoi_id, data_dict)
    @staticmethod
    def get_by_buoi(buoi_id):
        return DiemDanh.get_by_buoi(buoi_id)
    @staticmethod
    def count_by_buoi(buoi_id):
        return DiemDanh.count_by_buoi(buoi_id)
