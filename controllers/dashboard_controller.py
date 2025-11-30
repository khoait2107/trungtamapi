from models.dashboard import Dashboard

class DashboardController:

    @staticmethod
    def get_stats():
        return Dashboard.get_stats()

    @staticmethod
    def get_hocvien_by_capdo():
        return Dashboard.get_hocvien_by_capdo()

    @staticmethod
    def get_lich_tuan():
        return Dashboard.get_lich_tuan()

    @staticmethod
    def get_top_gv():
        return Dashboard.get_top_gv()
