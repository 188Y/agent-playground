# DECISIONS · 技术选型记录

> 每条决策固定四段：**背景 / 决策 / 理由 / 替代方案**。
> 面试问"为什么用 A 不用 B"时全靠这份文档；写下来是为了不重复争论、也为了讲得出来。

---

## 第 1 周

### D001 · 构建工具：pyproject.toml + setuptools

- **背景**：第 1 周要建立"可安装的包"，摆脱单文件脚本，需要一个统一的元数据声明方式。
- **决策**：用 `pyproject.toml` 声明元数据，`setuptools` 作为 build backend，`pip install -e .` 可编辑安装。
- **理由**：现代 Python 的统一标准，pip / build / uv 都认；一个文件说清构建方式、依赖、入口、打包范围；`-e` 模式改代码即时生效，适合骨架期快速迭代。
- **替代方案**：`setup.py`（旧式，正被淘汰）；手动 `sys.path.append`（不可安装、换目录就散）。

### D002 · 代码质量：ruff + mypy

- **背景**：要把"学生代码"升级成"工程代码"，需要格式与静态检查的自动闸门。
- **决策**：ruff 负责 format + lint（起步规则 `E/F/I`），mypy 负责类型检查（`check_untyped_defs=true`），dev 依赖随 `.[dev]` 安装。
- **理由**：ruff 一个工具顶 black + flake8 + isort，速度快；起步只开 `E/F/I` 避免一上来被几百条规则淹没；mypy 开 `check_untyped_defs` 连无标注函数体也查，性价比高。
- **替代方案**：black + flake8 + isort 三件套（配置多、慢）；只靠人工 review（不可复现）。

### D003 · 日志：logging 替代 print，配置集中在 core/logging.py

- **背景**：输出需要带时间、模块、级别，便于排查和分级过滤。
- **决策**：root logger + 单一 `StreamHandler(stderr)`，格式 `时间 | 级别 | 模块 | 消息`；由入口 `main()` 调用 `setup_logging()` 一次，业务模块用 `logging.getLogger(__name__)`。
- **理由**：`%(name)s` 取 `__name__` 自动带模块名，无需额外传参；显式 handler + `handlers.clear()` 避免重复配置导致日志重复打印；配置放入口、业务只管打日志，是标准分工。
- **替代方案**：继续使用 print（无级别、无时间戳、无法过滤）；`logging.basicConfig()`（只在首次调用生效，测试时不好重置）。

### D004 · CLI：typer，且入口保留 main() 函数

- **背景**：需要 `python -m app.main --help` 能跑，同时 `[project.scripts]` 的 `agent-playground` 命令不能失效。
- **决策**：用 typer 建 `app = typer.Typer()`，命令挂 `@app.command()`；保留普通函数 `main()`，在其中调用 `app()` 与 `setup_logging()`。
- **理由**：typer 基于类型提示自动生成 --help 和参数校验，样板代码少；**关键约束**是 `app.main:main` 必须指向可调用对象——Typer 实例不可直接调用，所以必须包一层 `main()` 函数。
- **替代方案**：argparse（零依赖但样板代码多）；把 `app.main:main` 直接指向 Typer 实例（会导致安装后的命令崩溃）。

### D005 · 目录分层：app / core / services / tools / tests，依赖单向向下

- **背景**：旧脚本把读配置、调接口、清洗、打印全塞在一个 main 里，职责混杂、无法单测。
- **决策**：app（入口组装）/ services（外部服务、LLM 调用）/ tools（纯函数）/ core（配置、日志，最底层）/ tests（测试，不进包），依赖只允许上层调用下层。
- **理由**：core 沉底避免循环依赖；services 隔离有副作用的外部调用，便于 mock；tools 纯函数最好测；入口保持薄，将来换 CLI/Web 只改 app 一层。
- **替代方案**：单文件脚本（已放弃）；让 core 反向 import services（会产生循环依赖）。

### D006 · 环境隔离：每个项目独立 venv

- **背景**：练习目录 D:\practice_python 与主项目 D:\agent-playground 依赖不同，解释器混用导致 import 报红。
- **决策**：每个项目各自 `python -m venv .venv`，并用 `.vscode/settings.json` 的 `python.defaultInterpreterPath` + `python.analysis.extraPaths` 绑定编辑器解释器。
- **理由**：依赖互不污染；编辑器与命令行用同一解释器，消除"能跑但报红"的割裂；配置进仓库可复现。
- **替代方案**：全局安装所有包（版本冲突、换机器失效）。

---

### 待定技术栈（后续周再定，先记清单建议当锚点）

| 项         | 清单建议                                       | 何时定            |
| ---------- | ---------------------------------------------- | ----------------- |
| 大模型     | DeepSeek / 通义千问（OpenAI 兼容接口）         | 第 3 周首次调用前 |
| Embedding  | bge-m3（本地）或 text-embedding-3-small（API） | 第 10 周 RAG      |
| 向量库     | Chroma（开发）→ 后续可换 Milvus/pgvector       | 第 10 周          |
| Agent 框架 | LangGraph 为主，LangChain 当零件库             | 第 5–7 周         |
| 服务层     | FastAPI + uvicorn                              | 第 14 周          |

> 注意：待定项现在只是清单建议，**尚未经过自己验证**，不要当成已做的技术决策写进简历。等真正用过、踩过坑、能讲出"为什么"再移入上面的正式决策列表。

---

## 第 2 周

1.用pydantic而不是‘json.loads + dict.get’：后者缺字段返回None，类型错不报，多字段静默忽略。

2.extra=“forbid”, 拦住LLM幻觉出来的多余字段

3.strict=True 拦住‘123’  -> '"123"' 这种隐式转换， 宁可报错也不悄悄修。

4.safe_parse 用可注入call_model ,第 2 周没有 LLM 客户端，先用假函数测干净重试逻辑；第 3 周传入 `llm_client.chat` 即可。
