import logging
import sys  # 导入 sys 模块用于获取标准错误输出流（sys.stderr）

LOG_FORMAT = "%(asctime)s | %(levelname)-5s | %(name)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


"""默认日志级别为 logging.INFO(即只输出 INFO、
WARNING、ERROR、CRITICAL 级别的日志，忽略 DEBUG)
"""


def setup_logging(level: int = logging.INFO) -> None:
    handler = logging.StreamHandler(
        sys.stderr
    )  # 创建一个输出到标准错误流（stderr）的处理器
    handler.setFormatter(logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT))

    root = logging.getLogger()  # 如果不传参数，获取的是 Root Logger（根记录器）
    root.setLevel(level)  # 设置最低过滤级别
    root.handlers.clear()  # 清空 Root Logger 上已经绑定的所有 Handler
    root.addHandler(handler)
