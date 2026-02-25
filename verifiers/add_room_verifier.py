from cffi.verifier import Verifier

from data_access.cache.room_cache import RoomCache
from data_access.dao.relation_dao import RelationDAO
from db.data_register import data_chek


class AddRoomVerifier(Verifier):

    @staticmethod
    @data_chek("top_contains_user")
    def check_contains_user(context, args):
        user_id = args["user_id"]
        studyroom_id = args["studyroom_id"]
        assert RoomCache(context["redis"]).get_score(user_id, studyroom_id) is not None

    @staticmethod
    @data_chek("top_not_contains_user")
    def check_contains_user(context, args):
        user_id = args["user_id"]
        studyroom_id = args["studyroom_id"]
        assert RoomCache(context["redis"]).get_score(user_id, studyroom_id) is None

    @staticmethod
    @data_chek("exist_relation")
    def check_exist_relation(context, args):
        user_id = args["user_id"]
        res = RelationDAO(context["mysql"]).select_relation_byuserId(user_id)
        assert len(res) == 1

    @staticmethod
    @data_chek("not_exist_relation")
    def check_exist_relation(context, args):
        user_id = args["user_id"]
        res = RelationDAO(context["mysql"]).select_relation_byuserId(user_id)
        assert res is None or len(res) == 0