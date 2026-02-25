import allure
import pytest

from conf import setting
from conf.operationConfig import OperationConfig
from core.case_executor import RequestBase
from core.data_assertion_engine import DataAssertionEngine
from core.rest_client import RestClient
from data_access.cache.room_cache import RoomCache
from data_access.dao.relation_dao import RelationDAO
from utils.file_ops.readyaml import get_testcase_yaml
from utils.func_utils import FuncUtils
from utils.recordlog import logs


class TestRoomOperation:

    @pytest.fixture(scope="class", autouse=True)
    def operate_user(self):
        try:
            api_info = get_testcase_yaml('./data/loginName.yaml')
            RequestBase().specification_yaml(api_info[0][0], api_info[0][1])
        except Exception as e:
            logs.error(f'登录接口出现异常，导致后续接口无法继续运行，请检查程序！，{e}')
            exit()

    @pytest.fixture(scope="class", autouse=True)
    def room_operate_precession(self, mysql_conn, redis_conn, request):
        test_case = request.param
        case_name = test_case.get('case_name')
        user_id = 25
        studyroom_id = 75
        relation_dao = RelationDAO(mysql_conn)
        room_cache = RoomCache(redis_conn)
        client = RestClient()
        base_url = OperationConfig().get_section_for_data('api_envi', 'host')
        base_url.rstrip("/")
        add_path = "relation/add"
        start_path = "relation/start"
        stop_path = "relation/stop"
        authorizathon = FuncUtils().get_extract_data("token")
        json = {"userId": user_id, "studyroomId": studyroom_id}
        headers = {"Content-Type": "application/json" ,"Authorization": authorizathon}
        try:
            if "暂停中" in case_name:
                client.request("POST", f"{base_url}/{add_path}", json=json, headers=headers)
                client.request("PATCH", f"{base_url}/{stop_path}", json={}, headers=headers)
            if "学习中" in case_name:
                client.request("POST", f"{base_url}/{add_path}", json=json, headers=headers)
                client.request("PATCH", f"{base_url}/{start_path}", json={}, headers=headers)
            yield
        except Exception as e:
            logs.error(f"前置准备处理错误:{e}")
            yield
        finally:
            if "暂停中" in case_name or "学习中" in case_name:
                relation_dao.delete_relation_study(user_id, studyroom_id)
                room_cache.exit_room(user_id, studyroom_id)
                room_cache.room_number_decrea(studyroom_id)

    @allure.story("开始学习")
    # @pytest.mark.run(order=1)
    @pytest.mark.parametrize('base_info,testcase,room_operate_precession',
                             [(base_info,testcase,testcase) for base_info,testcase in
                             get_testcase_yaml("./data/single_interface/room_operation/start_study.yaml")],
                             indirect=['room_operate_precession'])
    def test_start_study(self, base_info, testcase, api_client, context, room_operate_precession):
        allure.dynamic.title(testcase.get('case_name'))
        with allure.step(f"请求接口，{base_info.get('api_name')}"):
            api_client.specification_yaml(base_info,testcase)
            if 'data_validation' in testcase:
                relus = testcase.get('data_validation')
                DataAssertionEngine(context).data_validate(relus)

    @allure.story("暂停学习")
    # @pytest.mark.run(order=2)
    @pytest.mark.parametrize('base_info,testcase,room_operate_precession',
                             [(base_info,testcase,testcase) for base_info,testcase in
                             get_testcase_yaml("./data/single_interface/room_operation/stop_study.yaml")],
                             indirect=['room_operate_precession'])
    def test_stop_study(self, base_info, testcase, api_client, context, room_operate_precession):
        allure.dynamic.title(testcase.get('case_name'))
        with allure.step(f"请求接口，{base_info.get('api_name')}"):
            api_client.specification_yaml(base_info,testcase)
            if 'data_validation' in testcase:
                relus = testcase.get('data_validation')
                DataAssertionEngine(context).data_validate(relus)

    @allure.story("结束学习")
    # @pytest.mark.run(order=3)
    @pytest.mark.parametrize('base_info,testcase,room_operate_precession',
                             [(base_info,testcase,testcase) for base_info,testcase in
                             get_testcase_yaml("./data/single_interface/room_operation/end_study.yaml")],
                             indirect=['room_operate_precession'])
    def test_end_study(self, base_info, testcase, api_client, context, room_operate_precession):
        allure.dynamic.title(testcase.get('case_name'))
        with allure.step(f"请求接口，{base_info.get('api_name')}"):
            api_client.specification_yaml(base_info,testcase)
            if 'data_validation' in testcase:
                relus = testcase.get('data_validation')
                DataAssertionEngine(context).data_validate(relus)