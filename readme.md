# 伴学岛 (sroom) 接口自动化测试框架

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/framework-Pytest%208.3.5-green.svg)](https://docs.pytest.org/)
[![Report](https://img.shields.io/badge/report-Allure-orange.svg)](https://docs.qameta.io/allure/)
[![CI/CD](https://img.shields.io/badge/build-Jenkins-blue.svg)](https://www.jenkins.io/)

本项目是一套基于 **Python + Pytest + Requests + Allure** 构建的生产级接口自动化测试解决方案，专为“伴学岛”项目定制。框架采用 **数据驱动测试 (DDT)** 核心架构，深度集成了 **自动化鉴权治理**、**多源数据状态对账** 以及 **企业级 CI/CD 流水线**，适用于中大型系统的回归测试与质量保障体系。
本项目是一套基于 **Python + Pytest + Requests + Allure** 构建的生产级接口自动化测试解决方案，专为“伴学岛”项目定制。框架采用 **数据驱动测试 (DDT)** 核心架构，深度集成了 **自动化鉴权治理**、**多源数据状态对账** 以及 **企业级 CI/CD 流水线**，适用于中大型系统的回归测试与质量保障体系。

* 🔗 **测试用例**：[在线查看用例](https://lxy-testcases.netlify.app)
* 📊 **测试报告**：[在线查看报告](https://glowing-youtiao-653d66.netlify.app)
## 🚀 核心特性

* **深度数据驱动架构 (DDT)**：测试数据与核心执行流完全解耦，通过编写精简的 YAML 文件即可完成单接口或复杂业务链路（Scenario）的测试编排。
* **AOP 思想的中间件对账校验**：首创 `@data_chek` 智能装饰器注册机制。在完成接口 HTTP 状态断言之余，支持无缝切入 MySQL、Redis 等底层数据的状态对账（如：自习室容量增减验证、Redis 排行榜 Score 校验），并将校验过程与 SQL 参数自动注入 Allure 报告。
* **全能自动化断言引擎 (`AssertionEngine`)**：
  * 支持 JSONPath 精准提取与校验。
  * 支持 `eq` (全等)、`contains` (包含)、`gt/lt` (数值比对)、`regex` (正则匹配) 以及 `response_time` (响应性能阈值校验)。
* **动态变量与表达式引擎 (`DataHandler`)**：支持在 YAML 测试数据中直接注入 `${func(args)}` 表达式（如 `${get_extract_data(token)}`, `${timestamp()}`），引擎将通过反射机制自动进行变量替换与动态求值。
* **Token 生命周期自动化治理**：底层 `RestClient` 自动接管 `requests.Session` 并实现 401 状态码拦截，触发 Token 自动无感刷新，并动态更新至全局变量池 (`extract.yaml`)。
* **全自动化 CI/CD 闭环**：内置 `Dockerfile` 和 `Jenkinsfile`，支持从拉取代码、镜像构建、容器化测试运行、Allure 报告生成，到自动 Push 报告至 GitHub Pages 的全生命周期管理，并包含完备的钉钉机器人（DingRobot）测试摘要告警。

## 📂 工程目录结构

```text
auto-test/
├── conf/                 # 框架核心配置项 (config.ini 环境变量、setting.py 常量控制)
├── core/                 # 测试核心执行引擎
│   ├── assertion_engine.py      # 全能响应断言引擎
│   ├── case_executor.py         # 核心用例执行流解析器
│   ├── data_assertion_engine.py # 数据库/Redis等中间件校验引擎
│   ├── data_handler.py          # YAML 动态变量表达式解析器
│   └── rest_client.py           # HTTP 客户端封装 (拦截器、自动刷新 Token)
├── data/                 # 测试数据驱动中心 (YAML 文件)
│   ├── business_interface/      # 复杂多步业务场景编排 (如: 全流程购买场景)
│   └── single_interface/        # 单接口边界值及异常场景全覆盖
├── data_access/          # 数据访问层 (DAO 模式)
│   ├── cache/                   # Redis 缓存查询及操作封装 (如: room_cache.py)
│   └── dao/                     # MySQL 数据持久层操作封装 (如: room_dao.py)
├── db/                   # 连接池及校验注册中心 (PooledDB, RedisPool)
├── report/               # 测试结果存储区 (临时 JSON/TXT, Allure HTML)
├── testcase/             # 测试脚本集合 (Pytest 执行入口)
├── utils/                # 通用工具箱 (丁丁告警、加解密、文件读写、CSV操作等)
├── verifiers/            # AOP 数据校验器库 (基于 @data_chek 注册的校验规则)
├── Dockerfile            # 自动化测试容器构建配置
├── Jenkinsfile           # Jenkins 流水线编排脚本
├── requirements.txt      # 依赖环境清单
└── run.py                # 框架本地主启动入口
```

## 🛠️ 技术栈清单

| 技术分类 | 核心选型与版本 |
| :--- | :--- |
| **测试框架** | Pytest 8.3.5 |
| **底层协议** | Requests 2.32.4 |
| **报告渲染引擎** | Allure-pytest 2.15.3 |
| **连接池管理** | DBUtils 3.1.2 |
| **数据库/中间件** | PyMySQL 1.1.2, Redis 6.1.1, ClickHouse-driver, PyMongo |
| **数据解析** | PyYAML 6.0.3, Jsonpath 0.82.2, Pandas |
| **持续集成环境** | Jenkins, Docker (python:3.8-slim) |

## 🏁 快速启动指南

### 1. 本地环境准备
请确保本地已安装 Python 3.8+ 环境，并在根目录执行以下命令安装依赖：
```bash
pip install -r requirements.txt -i [https://mirrors.aliyun.com/pypi/simple/](https://mirrors.aliyun.com/pypi/simple/)
```
### 2. 环境配置
复制或修改 conf/config.ini 文件，填入您的测试环境配置：
```text
[api_envi]

host = http://your-api-server-ip:port

[MYSQL]
host = your-mysql-host
port = 3306
username = root
password = your-password
database = your-db-name

[REDIS]
host = your-redis-host
password = your-password
...
```
### 3. 执行测试
方式一：通过主启动文件运行（推荐）
此方式会自动清理历史数据，并执行项目配置的报告生成策略。
```bash
python run.py
```
方式二：通过 Pytest 原生命令运行
```bash
pytest ./testcase -vs --alluredir=./report/temp --clean-alluredir
```
执行完毕后，可通过以下命令本地预览精美的 Allure 报告：
```bash
allure serve ./report/temp
```
## 📝 测试用例编写范例 (YAML)

在 `data/` 目录下新建 YAML 文件即可完成测试开发，无需编写 Python 代码。

### 单接口测试范例

```yaml
- baseInfo:
    api_name: 加入自习室接口
    url: /relation/add
    method: POST
    header:
      Content-Type: application/json
      Authorization: ${get_extract_data(token)} # 动态读取依赖变量
  testCase:
    - case_name: "所有必选参数齐全且正确，加入自习室成功"
      json:
        userId: 25
        studyroomId: 75
      validation:  # 接口层断言
        - contains: { 'status_code': 200 }
        - eq: { 'code': 1 }
        - response_time: 1.5
      data_validation: # 深度中间件状态对账验证
        - check: top_contains_user
          args: { "user_id": 25, "studyroom_id": 75 }
        - check: exist_relation
          args: { "user_id": 25 }
```
## 🤝 持续集成与消息通知

本项目已全面接入 CI 流水线。代码 Push 或合并至主分支后，Jenkins 会自动：

1. 执行 `docker build` 构建全新测试镜像。
2. 挂载测试环境配置文件执行全量回归测试。
3. 将 Allure 测试报告通过 Git 推送至专用的 GitHub Pages 分支 (`test-reports`)。
4. 汇总 `Pass/Fail/Skip/Error` 核心数据，通过配置好的 `dingRobot.py` 将结果一键推送到钉钉研发测试群聊。

---

**Author:** lxy
**Project:** 伴学岛 (sroom) 接口自动化测试工程