from models.role import Role
from models.feature import Feature
from models.role_feature import RoleFeature

class RoleController:

    @staticmethod
    def get_permissions(role_id):
        # Lấy thông tin chức danh
        role = Role.get(role_id)

        # Lấy tất cả các chức năng
        features = Feature.get_all()

        # Quyền đã gán
        assigned = RoleFeature.get_features_of_role(role_id)

        # =============================
        # CHUYỂN Row → dict để jsonify
        # =============================
        role_dict = dict(role) if role else None
        features_list = [dict(f) for f in features]

        return {
            "role": role_dict,
            "features": features_list,
            "assigned": assigned
        }

    @staticmethod
    def save_permissions(role_id, feature_ids):
        """
        feature_ids là list Feature_ID được chọn từ giao diện
        """
        # Xóa quyền cũ
        RoleFeature.delete_all(role_id)

        # Thêm quyền mới
        for fid in feature_ids:
            RoleFeature.add(role_id, fid)

    @staticmethod
    def get_all_roles():
        return Role.get_all()
