import re
from utils.func_utils import FuncUtils
from utils.recordlog import logs


class DataHandler:
    """
    重构后的数据处理器
    核心优势：支持递归解析、保留原始数据类型、单例调用工具类
    """

    def __init__(self):
        # 1. 实例化一次，避免重复创建对象导致性能浪费
        self.obj = FuncUtils()
        # 正则预编译：匹配 ${func(args)}
        self.pattern = re.compile(r"\${(\w+)\((.*?)\)}")

    def parse_dynamic_values(self, data):
        """递归遍历处理任意类型的数据 (dict, list, str)"""
        if isinstance(data, dict):
            return {k: self.parse_dynamic_values(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self.parse_dynamic_values(i) for i in data]
        elif isinstance(data, str):
            return self._process_string(data)
        else:
            # 其他类型（int, float, bool, None）直接返回
            return data

    def _process_string(self, data):
        """核心解析逻辑"""
        # 2. 判断是否是“完全匹配” -> 旨在保留函数返回值的原始类型
        # 例如 data = "${get_random_int()}"，函数返回 100，这里直接返回 int(100)
        match = self.pattern.fullmatch(data)
        if match:
            return self._execute_func(match.group(1), match.group(2))

        # 3. 判断是否是“部分匹配” -> 旨在拼接字符串
        # 例如 data = "user_${get_time()}"，这里必须返回字符串
        if "${" in data:
            return self.pattern.sub(lambda m: str(self._execute_func(m.group(1), m.group(2))), data)

        return data

    def _execute_func(self, func_name, args_str):
        """执行 DebugTalk 中的函数"""
        try:
            # 解析参数：将 "a,b,c" 转为 ['a', 'b', 'c']
            args = [a.strip() for a in args_str.split(',')] if args_str else []

            # 反射调用
            if hasattr(self.obj, func_name):
                func = getattr(self.obj, func_name)
                return func(*args)
            else:
                logs.warning(f"DebugTalk 中未找到函数: {func_name}")
                return f"${{{func_name}({args_str})}}"  # 找不到函数时原样返回，方便排查
        except Exception as e:
            logs.error(f"函数 {func_name} 执行失败: {e}")
            return ""