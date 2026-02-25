import base64
import hashlib
import random
import uuid
import time
import datetime
import string
import os
import csv
from conf.setting import DIR_BASE
# 解耦：直接导入类，而不是在 __init__ 里实例化
from utils.file_ops.readyaml import YamlHandler

class FuncUtils:
    """
    设计原则：无状态、零依赖、单一职责（只负责计算和简单取值）
    """

    # ================= 1. 加密类 (纯计算) =================

    def md5(self, content):
        """MD5加密"""
        return hashlib.md5(str(content).encode("utf-8")).hexdigest()

    def base64(self, content):
        """Base64加密 (修复返回bytes的问题)"""
        return base64.b64encode(str(content).encode("utf-8")).decode('utf-8')

    # ================= 2. 时间类 (移除 Pandas) =================

    def get_timestamp(self, length=10):
        """获取时间戳 (支持10位和13位)"""
        t = time.time()
        return int(t * 1000) if int(length) == 13 else int(t)

    def get_time(self, days=0, fmt="%Y-%m-%d %H:%M:%S"):
        """
        通用时间获取函数，替代原来的 start_time, end_time 等一堆函数
        :param days: 偏移天数，0为当前，-1为昨天，1为明天
        :param fmt: 格式化模版
        """
        dt = datetime.datetime.now() + datetime.timedelta(days=int(days))
        return dt.strftime(fmt)

    # ================= 3. 数据读取类 (修复逻辑) =================

    def get_extract_data(self, key, mode=0):
        """
        读取 extract.yaml 变量
        :param key: 变量名
        :param mode: 0=随机, -1=返回逗号拼接字符串, 整数n=取第n个
        """
        # 直接调用静态方法，解耦
        data = YamlHandler.read_extract(key)
        if not data:
            return ""

        if isinstance(data, list):
            if int(mode) == 0:
                return random.choice(data)
            elif int(mode) == -1:
                return ",".join(str(i) for i in data)
            else:
                try:
                    return data[int(mode) - 1]  # 1代表取第0个，符合人类直觉
                except IndexError:
                    return data[-1]
        return data

    def generate_valid_string(
        self: object,
        total_length: int,
        prefix: str = "",
        suffix_type: str = "digits",
        allowed_chars: str = None
    ) -> str:
        if allowed_chars is None:
            chinese_chars = ''.join(chr(i) for i in range(0x4e00, 0x9fa6))
            punctuation = "，。、？！；：“”‘’（）【】《》—…·"
            allowed_chars = string.ascii_letters + string.digits + "_" + chinese_chars + punctuation

        try:
            total_length = int(total_length)
        except (TypeError, ValueError):
            raise ValueError(f"total_length 必须是整数，当前值: {total_length} (类型: {type(total_length).__name__})")

        if total_length <= 0:
            raise ValueError(f"total_length 必须大于0，当前值: {total_length}")

        prefix_len = len(prefix)
        suffix_len = total_length - prefix_len

        if suffix_len < 0:
            raise ValueError(
                "prefix+middle已经超出长度限制"
            )
            # 确定后缀
        if suffix_type == "uuid8":
            suffix = str(uuid.uuid4()).replace("-", "")[:suffix_len]  # 8位无横线UUID
        elif suffix_type == "digits":
            # 纯数字（0-9）
            suffix = ''.join(random.choices(string.digits, k=suffix_len))
        elif suffix_type == "letters":
            # 纯字母（大小写）
            suffix = ''.join(random.choices(string.ascii_letters, k=suffix_len))
        else:
            raise ValueError(f"未知随机类型: {suffix_type}")

        # 生成中间随机部分
        return prefix + suffix

    def read_csv(self, filename, line=0):
        """
        修复后的 CSV 读取
        :param line: 0=随机读取一行, >0=读取指定行
        """
        filepath = os.path.join(DIR_BASE, 'data', filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = list(csv.reader(f))
                if not reader: return ""

                # 修复逻辑：真正使用 line 参数
                if int(line) == 0:
                    return random.choice(reader)  # 返回 ['admin', '123']
                else:
                    idx = int(line) - 1
                    return reader[idx] if 0 <= idx < len(reader) else reader[-1]
        except Exception:
            return ""

    # ================= 4. 业务辅助 =================

    def random_int(self, min_val=1, max_val=100):
        return random.randint(int(min_val), int(max_val))

    def random_choice(self, choices_str):
        """通用随机选择: ${random_choice(A,B,C)}"""
        return random.choice(choices_str.split(','))