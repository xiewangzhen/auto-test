import traceback

import allure
import json
from utils.recordlog import logs
from functools import wraps

DATA_VERIFIER_REGISTER = {}

def data_chek(cmd_name):
    """
        智能装饰器：不仅负责注册，和自动包裹 Allure 报告逻辑
    """

    def decorator(func):

        # 内部包装函数 (AOP 拦截器)
        @wraps(func)
        def wrapper(conn, args):
            with allure.step(f"DB/中间件校验: [{cmd_name}]"):
                allure.attach(
                    json.dumps(args, ensure_ascii=False, indent=2),
                    name="输入参数",
                    attachment_type=allure.attachment_type.JSON
                )

            try:
                res = func(conn, args)
                allure.attach("校验通过", name="校验结果", attachment_type=allure.attachment_type.TEXT)
                return res
            except AssertionError as ae:
                logs.error(f"校验失败{cmd_name}:{ae}")
                allure.attach(str(ae), name="断言失败详情", attachment_type=allure.attachment_type.TEXT)
                raise ae
            except Exception as e:
                logs.error(f"系统异常{cmd_name}:{e}")
                allure.attach(traceback.format_exc(), name="异常栈堆", attachment_type=allure.attachment_type.TEXT)
                raise e
        # 注册表登记包装添加allure校验信息后的验证函数
        if cmd_name in DATA_VERIFIER_REGISTER:
            logs.info("操作已经存在，请注意检查是否会错误覆盖")
        DATA_VERIFIER_REGISTER[cmd_name] = wrapper

        return wrapper

    return decorator
