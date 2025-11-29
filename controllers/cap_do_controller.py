from models.cap_do import CapDo
from services.cache_service import invalidate

class CapDoController:

    @staticmethod
    def get_by_id(cd_id):
        return CapDo.get_by_id(cd_id)
    
    @staticmethod
    def get_all():
        return CapDo.get_all()