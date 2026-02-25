import allure
import pytest

from core.data_assertion_engine import DataAssertionEngine
from utils.file_ops.readyaml import get_testcase_yaml
from utils.recordlog import logs
from data_access.dao.room_dao import RoomDAO


@allure.feature("自习室管理模块（单接口）")
class TestStudyroomManager :

    @pytest.fixture(scope="function")
    def room_precession(self, request, mysql_conn):
        testcase = request.param
        case_name = testcase.get('case_name')
        studyroom_name = testcase.get('json').get('name')
        room_dao = RoomDAO(mysql_conn)
        try:
            if '已经存在' in case_name :
                room_dao.insert_room_byname(studyroom_name)
            yield
        except Exception as e:
            logs.error(e)
            yield
        finally:
            room_dao.delete_room_byname(studyroom_name)

    @allure.story("新增自习室")
    @pytest.mark.parametrize('base_info,testcase,room_precession',
                             [(base_info, testcase, testcase) for base_info, testcase in
                             get_testcase_yaml('./data/single_interface/studyroom/createStudyroom.yaml')],
                             indirect = ['room_precession'])
    def test_create_studyroom(self, base_info, testcase, api_client, room_precession, context):
        allure.dynamic.title(testcase.get('case_name'))
        with allure.step(f"请求接口{base_info.get('api_name')}"):
            api_client.specification_yaml(base_info, testcase)
            if 'data_validation' in testcase:
                relus = testcase.get('data_validation')
                DataAssertionEngine(context).data_validate(relus)

