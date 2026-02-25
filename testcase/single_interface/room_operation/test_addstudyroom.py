import allure
import pytest

from core.data_assertion_engine import DataAssertionEngine
from data_access.cache.room_cache import RoomCache
from data_access.dao.relation_dao import RelationDAO
from utils.file_ops.readyaml import get_testcase_yaml
from utils.recordlog import logs


@allure.feature("自习室模块，加入自习室单接口")
class TestAddRoom:

    @pytest.fixture(scope="function")
    def add_study_precession(self, mysql_conn, redis_conn, request):
        testcase = request.param
        cese_name = testcase.get("case_name")
        json = testcase.get('json')
        if json is not None:
            user_id = json.get("userId")
            studyroom_id = json.get("studyroomId")

        relation_dao = RelationDAO(mysql_conn)
        room_cache = RoomCache(redis_conn)

        try:
            if '已加入' in cese_name:
                relation_dao.add_room(user_id, studyroom_id)
                room_cache.add_room(user_id, studyroom_id)
                room_cache.room_number_increa(studyroom_id)
            yield
        except Exception as e:
            logs.info(e)
            yield
        finally:
            if "加入自习室成功" in cese_name or '已加入' in cese_name:
                relation_dao.delete_relation_study(user_id, studyroom_id)
                room_cache.exit_room(user_id, studyroom_id)
                room_cache.room_number_decrea(studyroom_id)


    @allure.story("加入自习室")
    @pytest.mark.parametrize('base_info,testcase,add_study_precession',
                             [(base_info,testcase,testcase) for base_info,testcase in
                             get_testcase_yaml("./data/single_interface/room_operation/add_studyroom.yaml")],
                             indirect=['add_study_precession'])
    def test_add_room(self, base_info, testcase, api_client, context, add_study_precession):
        allure.dynamic.title(testcase.get('case_name'))
        with allure.step(f"请求接口，{base_info.get('api_name')}"):
            api_client.specification_yaml(base_info,testcase)
            if 'data_validation' in testcase:
                relus = testcase.get('data_validation')
                DataAssertionEngine(context).data_validate(relus)

