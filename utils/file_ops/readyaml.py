import yaml
import os

from utils.recordlog import logs
from conf.setting import FILE_PATH


class YamlHandler:
    # 提取的数据存放文件
    EXTRACT_PATH = FILE_PATH['EXTRACT']

    def __init__(self, file_path=None):
        self.file_path = file_path

    def load_case(self):
        """加载测试用例"""
        if not self.file_path or not os.path.exists(self.file_path):
            logs.error(f"文件不存在: {self.file_path}")
            return []
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logs.error(f"YAML读取失败: {e}")
            return []

    @classmethod
    def clear_extract(cls):
        """
        清空变量池文件 (extract.yaml)
        """
        if os.path.exists(cls.EXTRACT_PATH):
            with open(cls.EXTRACT_PATH, 'w') as f:
                f.truncate()
            logs.info("已清空 extract.yaml 变量池")

    @classmethod
    def write_extract(cls, data):
        """写入 extract.yaml (覆盖更新模式)"""
        old_data = cls.read_extract() or {}
        # 合并新旧数据
        if isinstance(data, dict):
            old_data.update(data)

        try:
            with open(cls.EXTRACT_PATH, 'w', encoding='utf-8') as f:
                yaml.dump(old_data, f, allow_unicode=True, sort_keys=False)
        except Exception as e:
            logs.error(f"写入 extract 失败: {e}")

    @classmethod
    def read_extract(cls, key=None):
        """读取变量池"""
        if not os.path.exists(cls.EXTRACT_PATH):
            return {}
        try:
            with open(cls.EXTRACT_PATH, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f) or {}
                return data.get(key) if key else data
        except Exception:
            return {}


# ================= 关键：保留旧函数的适配器 =================
def get_testcase_yaml(file_path):
    """
    适配器函数：保持与旧代码的兼容性，供 @pytest.mark.parametrize 调用
    """
    handler = YamlHandler(file_path)
    data = handler.load_case()

    case_list = []
    # 解析 YAML 结构 [baseInfo, testCase]
    if data and isinstance(data, list):
        # 假设第一项是 baseInfo，后面没用到的不管
        # 但原来的结构通常是 list 包含 {baseInfo:..., testCase:[...]}
        # 这里做个容错处理，适配原有的复杂解析逻辑
        # 简单处理：如果整个文件是一个列表，直接返回供 pytest 参数化使用
        # 根据你原代码逻辑：
        # return [(base_info, case) for case in testCases]
        pass

        # 直接复用你原代码里的解析逻辑，这是最稳的：
    try:
        if len(data) <= 1:  # 只有一组大用例
            base_info = data[0].get('baseInfo')
            for case in data[0].get('testCase'):
                case_list.append((base_info, case))
        else:
            return data
    except Exception as e:
        logs.error(f"解析用例结构失败: {e}")

    return case_list

def get_scenario_yaml(file_path):
    """
    场景测试专用读取器
    返回结构：[ (场景1名字, 场景1步骤列表), (场景2名字, 场景2步骤列表) ]
    """
    handler = YamlHandler(file_path)
    data = handler.load_case()
    scenario_list = []

    if isinstance(data, list):
        for scenario in data:
            # 获取场景名
            name = scenario.get('scenario_name', '未命名场景')
            # 获取该场景下的所有步骤
            steps = scenario.get('steps')
            step_list = []
            for api in steps:
                base_info = api.get('baseInfo')
                for case in api.get('testCase'):
                    step_list.append((base_info, case))
            # 将其打包成一个元组，作为一条测试数据
            scenario_list.append((name, step_list))

    return scenario_list



