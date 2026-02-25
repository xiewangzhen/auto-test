import traceback

import allure
from db.data_register import DATA_VERIFIER_REGISTER
from utils.recordlog import logs


class DataAssertionEngine:
    def __init__(self, context):
        self.context = context

    def data_validate(self, rules):

        if not rules:
            return

        for rule in rules:
            check = rule.get('check')
            args = rule.get('args', {})

            verifier_func = DATA_VERIFIER_REGISTER[check]

            if verifier_func is None:
                error_msg = f"要校验的命令{check}不存在"
                logs.error(error_msg)
                allure.attach(error_msg, name="系统异常", attachment_type=allure.attachment_type.TEXT)
                raise ValueError(error_msg)

            try:
                verifier_func(self.context, args)
                allure.attach(f"{check}校验通过", name="执行结果", attachment_type=allure.attachment_type.TEXT)
                logs.info(f"{check}校验通过")

            except AssertionError as ae:
                # 3. 业务断言失败处理 (例如：查出来的状态不是 1)
                error_trace = traceback.format_exc()
                logs.error(f"校验失败: {ae}")
                allure.attach(str(ae), name="断言失败详情", attachment_type=allure.attachment_type.TEXT)
                allure.attach(error_trace, name="堆栈信息", attachment_type=allure.attachment_type.TEXT)
                raise ae  # 必须继续抛出，否则用例会显示 Pass

            except Exception as e:
                # 4. 代码级异常处理 (例如：DAO 里写错了 SQL 语法，或者断网了)
                error_trace = traceback.format_exc()
                logs.error(f"系统执行异常: {e}")
                allure.attach(str(e), name="系统执行崩溃", attachment_type=allure.attachment_type.TEXT)
                allure.attach(error_trace, name="堆栈信息", attachment_type=allure.attachment_type.TEXT)
                raise e
