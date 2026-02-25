import json
import allure
import re
import jsonpath
from utils.recordlog import logs
# 引入新引擎
from core.rest_client import RestClient
from core.assertion_engine import AssertionEngine
from utils.file_ops.readyaml import YamlHandler
# 引入数据处理器
from core.data_handler import DataHandler
from conf.operationConfig import OperationConfig


class RequestBase:
    def __init__(self):
        self.client = RestClient()
        self.asserter = AssertionEngine()
        self.parser = DataHandler()
        self.base_url = OperationConfig().get_section_for_data('api_envi', 'host')
    def specification_yaml(self, base_info, test_case):  # 保持原方法名不变！
        """
        核心执行流：解析 -> 请求 -> 提取 -> 断言
        """
        try:
            # 1. 动态变量替换 (${token} -> values)
            base_info = self.parser.parse_dynamic_values(base_info)
            test_case = self.parser.parse_dynamic_values(test_case)

            # 2. 组装参数
            api_path = base_info.get('url')
            # 如果 YAML 里写的已经是完整 http 开头的地址，就不拼接；否则拼接 base_url
            if api_path.lower().startswith("http"):
                url = api_path
            else:
                # 处理可能多余的斜杠 (防止 http://x.com/ + /api 变成 //api)
                host = self.base_url.rstrip('/')
                path = api_path.lstrip('/')
                url = f"{host}/{path}"

            api_name = base_info.get('api_name')
            method = base_info.get('method')
            headers = base_info.get('header')
            cookies = base_info.get('cookies')
            logs.info("url:" + url)
            # 3. 记录请求日志到 Allure
            self._log_step(api_name, url, method, headers, test_case)

            # 4. 发送请求
            # 智能识别参数类型 (json/data/params)
            req_kwargs = {"headers": headers, "cookies": cookies}
            if 'json' in test_case: req_kwargs['json'] = test_case['json']
            if 'data' in test_case: req_kwargs['data'] = test_case['data']
            if 'params' in test_case: req_kwargs['params'] = test_case['params']

            # 处理文件上传
            if 'files' in test_case:
                files = {}
                for k, v in test_case['files'].items():
                    files[k] = open(v, 'rb')
                req_kwargs['files'] = files

            response = self.client.request(method, url, **req_kwargs)

            # 5. 参数提取 (Extract)
            # 兼容 extract 和 extract_list
            self._handle_extract(test_case.get('extract'), response)
            self._handle_extract(test_case.get('extract_list'), response)

            # 6. 断言 (Validation)
            if test_case.get('validation'):
                self.asserter.validate(response, test_case['validation'])

        except Exception as e:
            logs.error(f"用例执行失败: {str(e)}")
            raise e

    def _handle_extract(self, rules, response):
        """统一提取逻辑：支持正则和JSONPath"""
        if not rules: return

        for var_name, expr in rules.items():
            value = None
            # 正则提取
            if '(' in expr and ')' in expr:
                match = re.search(expr, response.text)
                if match: value = match.group(1)
            # JSONPath 提取
            elif '$' in expr:
                try:
                    res_json = response.json()
                    match = jsonpath.jsonpath(res_json, expr)
                    if match: value = match[0]
                except:
                    pass

            # 写入变量池
            if value is not None:
                YamlHandler.write_extract({var_name: value})
                logs.info(f"提取变量: {var_name} = {value}")

    def _log_step(self, name, url, method, headers, params):
        allure.attach(f"{method} {url}", "请求信息", allure.attachment_type.TEXT)
        allure.attach(json.dumps(params, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)