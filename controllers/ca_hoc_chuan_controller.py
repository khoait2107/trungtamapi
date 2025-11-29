from models.ca_hoc_chuan import CaHocChuan
from services.cache_service import invalidate

class CaHocChuanController:
    @staticmethod
    def get_by_id(ca_id):
        return CaHocChuan.get_by_id(ca_id)