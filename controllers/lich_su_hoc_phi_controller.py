from models.lich_su_hoc_phi import LichSuHocPhi

class LichSuHocPhiController:
    @staticmethod
    def get_by_id(hp_id):
        return LichSuHocPhi.get_by_id(hp_id)
    @staticmethod
    def add(data):
        return LichSuHocPhi.add(data)
