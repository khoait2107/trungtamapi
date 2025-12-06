from models.co_so import CoSo
from services.cache_service import get_or_set, invalidate

class CoSoController:

    @staticmethod
    def get_co_so(cs_id: int):
        key = f"coso_{cs_id}"
        return get_or_set(key, lambda: CoSo.get_by_id(cs_id))

    @staticmethod
    def get_all():
        return get_or_set("coso_all", CoSo.get_all)