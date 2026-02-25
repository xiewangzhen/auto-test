from cffi.verifier import Verifier

from data_access.cache.room_cache import RoomCache
from data_access.dao.relation_dao import RelationDAO
from db.data_register import data_chek


class RoomOperationVerifier(Verifier):

    @staticmethod
    @data_chek("is_stop_state")
    def check_stop_state(context, args):
        user_id = args["user_id"]
        res = RelationDAO(context["mysql"]).select_state_byuserId(user_id)
        assert int(res) == 2

    @staticmethod
    @data_chek("is_start_state")
    def check_start_state(context, args):
        user_id = args["user_id"]
        res = RelationDAO(context["mysql"]).select_state_byuserId(user_id)
        assert int(res) == 1

