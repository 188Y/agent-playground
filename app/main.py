"""agent-playground 的程序入口。

既支持 `python -m app.main` 直接运行，也作为已安装包
`agent-playground` 命令的入口（见 pyproject.toml 的 [project.scripts]）。
"""

import logging

import typer

from core.logging import setup_logging

logger = logging.getLogger(__name__)
app = typer.Typer(help="agent-playground 命令行工具")


@app.command()
def hello(name: str = "world") -> None:
    logger.info("你好, %s", name)


def main() -> None:
    """程序主入口。"""
    setup_logging()
    app()


if __name__ == "__main__":
    main()
