import allure
import pytest

from utils.file_ops.readyaml import get_testcase_yaml


@allure.feature("登录模块，单接口")
class TestLoginAPI:

    @allure.story("登录")
    @pytest.mark.parametrize('base_info,testcase', get_testcase_yaml("./data/single_interface/login/login.yaml"))
    def test_login(self, base_info, testcase, api_client):
        allure.dynamic.title(testcase.get('case_name'))
        with allure.step(f"请求接口，{base_info.get('api_name')}"):
            api_client.specification_yaml(base_info,testcase)
