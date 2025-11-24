# controllers/hoc_phi_controller.py
from models.hoc_phi import HocPhi
from services.cache_service import get_or_set


class HocPhiController:

    @staticmethod
    def bang_gia(capdo_id: int):
        key = f"hocphi_capdo_{capdo_id}"
        return get_or_set(key, lambda: HocPhi.bang_gia_by_capdo(capdo_id))

    @staticmethod
    def tra_cuu_gia(capdo_id: int, sotuan: int):
        key = f"hocphi_capdo_{capdo_id}_sotuan_{sotuan}"
        return get_or_set(key, lambda: HocPhi.find_gia(capdo_id, sotuan))
