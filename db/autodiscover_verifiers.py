# common/utils.py
import pkgutil
import importlib
import logging
# 指向你的验证器存放目录的包名
import verifiers as verifiers_pkg

def autodiscover_verifiers():
    """
    自动扫描 common/verifiers 目录下的所有模块，触发装饰器注册
    """
    # 获取包的路径
    package_path = verifiers_pkg.__path__
    prefix = verifiers_pkg.__name__ + "."

    # 遍历该目录下的所有文件
    for _, name, _ in pkgutil.iter_modules(package_path, prefix):
        try:
            # 动态导入模块 (这一步会触发 @db_checker 执行)
            importlib.import_module(name)
            # logging.info(f"已扫描模块: {name}")
        except Exception as e:
            logging.error(f"加载验证模块失败 {name}: {e}")