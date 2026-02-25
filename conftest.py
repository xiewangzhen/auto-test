# -*- coding: utf-8 -*-
import time

import pytest

from db.autodiscover_verifiers import autodiscover_verifiers
from db.connection import MysqlPool, ConnectRedis
from utils.file_ops.readyaml import YamlHandler
from utils.file_ops.removefile import remove_file
from utils.dingRobot import send_dd_msg
from core.case_executor import RequestBase
from conf.setting import dd_msg

import warnings

@pytest.fixture(scope="session", autouse=True)
def clean_environment():
    """
    全局初始化：清理环境、报告和变量池
    """
    warnings.simplefilter('ignore', ResourceWarning)

    # 1. 清空 extract.yaml 变量池
    YamlHandler.clear_extract()

    # 2. 清理旧报告
    remove_file("./report/temp", ['json', 'txt', 'attach', 'properties'])

@pytest.fixture(scope="session")
def api_client():
    """
    全局 API 客户端 Fixture
    作用：整个执行过程只实例化一次 RequestBase，大幅提升性能
    """
    return RequestBase()

@pytest.fixture(scope="session", autouse=True)
def global_mysql_pool():
    pool = MysqlPool()
    yield pool
    pool.close_pool()

@pytest.fixture(scope="session", autouse=True)
def global_redis_pool():
    return ConnectRedis()

@pytest.fixture(scope="session", autouse=True)
def scan_data_verifiers():
    # 扫描所有中间件的断言校验操作并注册
    autodiscover_verifiers()


@pytest.fixture(scope="function")
def mysql_conn(global_mysql_pool):
    # [借出] 测试开始前：从池子里拿一个连接
    conn = global_mysql_pool.get_conn()

    yield conn  # 把取出来的单个连接，注入给测试用例

    # [归还] 测试结束后：把连接还给池子（注意，这里不是真关断，是归还）
    conn.close()

@pytest.fixture(scope="function")
def redis_conn(global_redis_pool):
    return global_redis_pool.get_client()


@pytest.fixture(scope="function")
def context(mysql_conn, redis_conn):
    return {"mysql": mysql_conn, "redis": redis_conn}




def generate_test_summary(terminalreporter):
    """生成测试结果摘要字符串"""
    total = terminalreporter._numcollected
    passed = len(terminalreporter.stats.get('passed', []))
    failed = len(terminalreporter.stats.get('failed', []))
    error = len(terminalreporter.stats.get('error', []))
    skipped = len(terminalreporter.stats.get('skipped', []))
    duration = time.time() - terminalreporter._sessionstarttime

    summary = f"""
    自动化测试结果，通知如下，请着重关注测试失败的接口，具体执行结果如下：
    测试用例总数：{total}
    测试通过数：{passed}
    测试失败数：{failed}
    错误数量：{error}
    跳过执行数量：{skipped}
    执行总时长：{duration}
    """
    print(summary)
    return summary


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    """自动收集pytest框架执行的测试结果并打印摘要信息"""
    summary = generate_test_summary(terminalreporter)
    if dd_msg:
        send_dd_msg(summary)
