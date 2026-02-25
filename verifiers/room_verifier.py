from cffi.verifier import Verifier

from data_access.dao.room_dao import RoomDAO
from db.data_register import data_chek


class RoomVerifier(Verifier):

    @staticmethod
    @data_chek("room_should_exist")
    def check_exist(context, args):
        res = RoomDAO(context["mysql"]).find_room_byname(args['name'])
        assert res is not None
        assert len(res) == 1
