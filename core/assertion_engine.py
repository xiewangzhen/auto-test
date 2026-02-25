import re
import jsonpath
import operator
import allure
from utils.recordlog import logs


class AssertionEngine:
    """
    重构后的全能断言引擎 (v2.0 修订版)
    """

    def validate(self, response, validation_list):
        """
        :param response: 接口返回的 response 对象 (包含 .json(), .text, .elapsed 等)
        :param validation_list: YAML 里定义的验证规则列表
        """
        # 1. 预处理数据，防止报错
        try:
            res_json = response.json()
        except Exception:
            res_json = {}

        res_text = response.text
        status_code = response.status_code
        # 获取响应时间(秒)
        res_time = response.elapsed.total_seconds()

        # 2. 遍历校验规则
        for item in validation_list:
            for check_type, expected_value in item.items():
                self._dispatch(check_type, expected_value,
                               response_obj=response,
                               res_json=res_json,
                               res_text=res_text,
                               res_time=res_time)  # 把时间也传进去

    def _dispatch(self, check_type, expected, **kwargs):
        """分发器：根据类型调用不同的检查方法"""
        try:
            if check_type == 'contains':
                self._check_contains(kwargs['res_text'], kwargs['response_obj'].status_code, expected)

            elif check_type == 'eq':
                self._check_eq(kwargs['res_json'], expected)

            elif check_type == 'neq':
                self._check_neq(kwargs['res_json'], expected)

            # 数值比较 (gt, lt)
            elif check_type in ['gt', 'lt']:
                self._check_numeric(kwargs['res_json'], expected, check_type)

            # 补回：响应时间断言
            elif check_type == 'response_time':
                self._check_time(kwargs['res_time'], expected)

            elif check_type == 'regex':
                self._check_regex(kwargs['res_text'], expected)

            else:
                logs.warning(f"跳过未知的断言类型: {check_type}")

        except AssertionError as e:
            # 捕获失败，记录到报告中
            allure.attach(str(e), f" 断言失败: {check_type}", allure.attachment_type.TEXT)
            logs.error(f"断言失败 -> {e}")
            raise e

    # ================= 具体实现方法 =================

    def _check_time(self, actual_time, max_seconds):
        """响应时间断言"""
        assert actual_time <= float(max_seconds), \
            f"响应过慢! 预期 < {max_seconds}s, 实际: {actual_time}s"
        logs.info(f" 时间校验通过: {actual_time}s < {max_seconds}s")

    def _check_contains(self, res_text, status_code, expected):
        """包含断言"""
        for k, v in expected.items():
            if k == "status_code":
                assert status_code == v, f"状态码错误! 预期: {v}, 实际: {status_code}"
            else:
                assert str(v) in res_text, f"响应未包含关键字! 预期: '{v}'"
        logs.info(" 包含断言通过")

    def _check_eq(self, res_json, expected):
        """相等断言"""
        for path, exp_val in expected.items():
            actual = self._extract_value(res_json, path)
            assert str(actual) == str(exp_val), \
                f"相等校验失败 [{path}]! 预期: {exp_val}, 实际: {actual}"
        logs.info(" 相等断言通过")

    def _check_neq(self, res_json, expected):
        """不相等断言"""
        for path, exp_val in expected.items():
            actual = self._extract_value(res_json, path)
            assert str(actual) != str(exp_val), \
                f"不相等校验失败 [{path}]! 值不应为: {actual}"
        logs.info(" 不相等断言通过")

    def _check_numeric(self, res_json, expected, op_type):
        """数值比较 (gt=大于, lt=小于)"""
        op_func = operator.gt if op_type == 'gt' else operator.lt
        op_cn = "大于" if op_type == 'gt' else "小于"

        for path, exp_val in expected.items():
            actual = self._extract_value(res_json, path)
            # 必须转 float 才能比大小
            try:
                actual_num, exp_num = float(actual), float(exp_val)
                assert op_func(actual_num, exp_num), \
                    f"数值校验失败 [{path}]! 实际值 {actual_num} 不 {op_cn} {exp_num}"
            except (ValueError, TypeError):
                raise AssertionError(f"字段 [{path}] 的值 '{actual}' 不是有效数字，无法比较")
        logs.info(f" 数值({op_type})断言通过")

    def _check_regex(self, res_text, expression):
        """正则断言"""
        pattern = expression.get('pattern') if isinstance(expression, dict) else expression
        assert re.search(pattern, res_text), f"正则未匹配! 表达式: {pattern}"
        logs.info(f" 正则断言通过")

    def _extract_value(self, res_json, path):
        """辅助方法: 提取 JSON 值"""
        if str(path).startswith('$'):
            # JSONPath 提取
            match = jsonpath.jsonpath(res_json, path)
            return match[0] if match else None
        else:
            # 普通 Key 提取
            return res_json.get(path)