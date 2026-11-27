# NOTES · 踩坑笔记

> 格式固定：**现象 / 排查过程 / 根因 / 最终方案 / 一句话面试版**
> 规则：每周日至少新增 1 条。这是秋招最值钱的资产。

---

## 第 1 周

### 骨架认知

app/ 入口，组装和启动　　services/ LLM 调用，外部服务

tools/ 纯函数，可复用的工具　　core/ 配置，日志，最底层

tests/ 验证测试，不进包

pyproject.toml 统一声明：构建方式，依赖，入口，打包范围

依赖方向：上层调用下层，下层绝不反向依赖上层（app → services/tools → core）。

---

### 坑 1 · pyproject.toml 字符串少一个引号，`pip install -e ".[dev]"` 崩溃

- **现象**（2026-11-20）：执行安装报 `tomllib.TOMLDecodeError: Illegal character '\n' (at line 24, column 69)`，栈底是 `tomllib.loads` 解析 pyproject.toml 失败。
- **排查过程**：报错直接给了行列号 → 打开 pyproject.toml 第 24 行 → 发现 `select = ["E", "F", "I]`，最后一项 `"I]` 少了闭合引号，`]` 被吞进字符串，解析器一直读到行尾换行才报错。
- **根因**：手写 TOML 时漏了一个双引号。TOML 是严格格式，一个引号不闭合整个文件就废。
- **最终方案**：改成 `select = ["E", "F", "I"]`。以后写完配置先用 `python -c "import tomllib; tomllib.load(open('pyproject.toml','rb'))"` 单独校验，别等到 pip 才暴露。
- **一句话面试版**：一次 pip 安装失败源于 TOML 数组里漏了个引号，说明配置文件的语法校验要独立于安装流程先跑，能把报错定位从几十层栈压缩到一行。

### 坑 2 · typer 只有一个命令时，`hello` 子命令"不存在"

- **现象**（2026-11-20）：写了 `@app.command()` 的 `hello`，但 `python -m app.main --help` 的 Usage 是 `python -m app.main [OPTIONS]`，没有 `Commands` 列表；执行 `python -m app.main hello --name` 报 `Option '--name' requires an argument`。
- **排查过程**：看 --help 输出发现 `hello` 不在命令列表、`--name` 直接挂在根上 → 判断命令被"提升"了 → 查 typer 行为确认。
- **根因**：typer 在 app 只注册了一个命令时，会自动"扁平化"——把唯一命令提升为根命令，不显示子命令层。此时 `hello` 被当成多余参数，`--name` 又没给值，于是报缺参数。
- **最终方案**：两种都可行——① 保持单命令，调用改成 `python -m app.main --name 小明`；② 想要 `hello` 这一层，就注册 ≥2 个命令（加个 `bye`），typer 就不会扁平化。
- **一句话面试版**：typer 单命令会被自动提升为根命令，所以 CLI 的 --help 结构取决于注册命令数，不是写了 `@app.command()` 就一定有子命令层。

### 坑 3 · mypy 报 "Source file found twice under different module names"

- **现象**（2026-11-22）：`mypy app core services tools` 报 `core\config.py: error: Source file found twice under different module names: "config" and "core.config"`，然后 `errors prevented further checking`。
- **排查过程**：确认各目录是否有 `__init__.py` → 五个目录全缺 → 对照之前从没报错的 agent-playground，那里每个包都有 `__init__.py`。
- **根因**：缺 `__init__.py` 时 mypy 无法确定包根。命令行传 `core` 让它把 config.py 算作顶层模块 `config`，而代码里 `from core.config import ...` 又把它算作 `core.config`——同一文件两个身份，冲突。
- **最终方案**：给 app/core/services/tools/tests 各建空 `__init__.py`（一键命令：`'app','core','services','tools','tests' | % { New-Item -ItemType File -Path "$_\__init__.py" -Force }`），或临时用 `mypy --explicit-package-bases app core services tools`。
- **一句话面试版**：mypy 的同名模块冲突通常不是类型问题而是包结构问题——缺 `__init__.py` 导致模块名推断歧义，补上包标记文件即可。

### 坑 4 · 新项目里编辑器一片红色波浪线，import 全报"无法解析"

- **现象**（2026-11-22）：在 D:\practice_python 打开 app/main.py，`import typer`、`from core.config import ...` 等模块名下方全是红线。
- **排查过程**：磁盘上 app/main.py 是空的（代码还没保存）→ 检查目录发现没有 .venv、没有 pyproject.toml、没有 __init__.py → 判断是解释器与工作区配置问题，不是语法错误。
- **根因**：三层叠加——① 该目录没独立环境，typer 装在别的项目 .venv 里，当前解释器找不到；② 编辑器没把项目根设为解析路径，本地包 core/services/tools 识别不到；③ 文件未保存。
- **最终方案**：在该目录 `python -m venv .venv` 并装齐 typer/pytest/ruff/mypy；新建 `.vscode/settings.json` 指定 `python.defaultInterpreterPath` 指向本目录 .venv、`python.analysis.extraPaths: ["."]`；Reload Window；按 Ctrl+S 保存文件。
- **一句话面试版**：编辑器的 import 红线要先区分"静态检查配置问题"和"真实运行错误"——前者靠选对解释器和设置源码根解决，跟代码语法无关。

### 坑 5· app core services tools test 里面没有创建__init__.py"

- **现象**: 导致在使用mypy是分析不清core 和后续导入的core.logging 哪个包根

---

## 第 2 周

### 坑1· strict=True 下数字不会自动转字符串

- **现象**：LLM 返回 `{"title": 123}`，`model_validate_json` 报 `string_type`。

- **排查过程**：打印 `exc.errors()`，看到 `loc=('title',)`、`type='string_type'`。

- **根因**：`ConfigDict(strict=True)` 关闭了 Pydantic 的宽松强制转换。

- **最终方案**：保留 strict，把错误回灌给模型重试；耗尽后抛 `StructuredParseError` 并保留原文。

- **一句话面试版**：LLM 输出要严格校验，否则类型错误会被悄悄带到下游。