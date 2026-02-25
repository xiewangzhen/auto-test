import allure
import pytest

from utils.file_ops.readyaml import get_scenario_yaml


@allure.feature("订单业务模块")
class TestOrderScenarios:

    @allure.story("复杂业务场景合集")
    # 这里使用的是新的读取器，返回的是 (场景名, 步骤列表)
    @pytest.mark.parametrize('scenario_name, steps',
                             get_scenario_yaml("./data/business_interface/businessScenario.yml"))
    def test_run_scenario(self, scenario_name, steps, api_client):
        # 1. 动态设置当前测试用例的标题 (Allure里显示为: 场景1_全流程成功购买)
        allure.dynamic.title(scenario_name)

        # 2. 内部循环执行步骤
        # 这就实现了：一个 Pytest 用例 = 一个完整的业务场景
        for step in steps:
            base_info = step[0]
            testcase = step[1]

            # 3. 使用 allure.step 记录每个小步骤
            step_name = f"步骤: {base_info.get('api_name')} - {testcase.get('case_name', '')}"

            with allure.step(step_name):
                # 4. 执行请求 (依然复用你的核心引擎)
                api_client.specification_yaml(base_info, testcase)