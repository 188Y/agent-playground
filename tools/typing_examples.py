from typing import Generic, Literal, Optional, Protocol, TypedDict, TypeVar, Union


# 1. Optional：值可能是 T，也可能是 None
def first_or_none(items: list[str]) -> Optional[str]:
    return items[0] if items else None

# typing--union  union[x,y] 等价于 x | y
# Union：多种类型之一
def show_id(value: Union[int, str]) -> str:
    return f"id={value}"

# 3. Literal：限定只能是这几个字面量
Role = Literal["user", "assistant", "system"]

def greet(role: Role) -> str:
    return f"hello {role}"

# 4. TypedDict：约束 dict 的字段名和字段类型
class TaskResult(TypedDict):
    task_id: int
    ok: bool
    message: Optional[str]


def make_result(task_id: int, ok: bool) -> TaskResult:
    return {
        "task_id": task_id,
        "ok": ok,
        "message": None if ok else "failed",
    }


# 5. Protocol：结构化子类型，不要求继承，只要求“有这个方法”
# 例如这里的parse 传统情况 如果没有继承父类 使用里面的方法 会报错
class Parsable(Protocol):
    def parse(self, raw: str) -> dict[str, str]:
        ...


class SimpleParser:
    def parse(self, raw: str) -> dict[str, str]:
        return {"raw": raw}


def parse_with(parser: Parsable, raw: str) -> dict[str, str]:
    return parser.parse(raw)

# 6. Generic 泛型：用 TypeVar 保持输入/输出类型一致
T = TypeVar("T")


def first_generic(items: list[T]) -> Optional[T]:
    return items[0] if items else None


class Box(Generic[T]):
    def __init__(self, value: T) -> None:
        self.value = value

    def get(self) -> T:
        return self.value


def main() -> None:
    print("Optional:", first_or_none(["a", "b"]), first_or_none([]))

    print("Union:", show_id(42), show_id("abc"))

    print("Literal:", greet("assistant"))

    result: TaskResult = make_result(1, False)
    print("TypedDict:", result)

    print("Protocol:", parse_with(SimpleParser(), "hello"))

    print("Generic:", first_generic([1, 2, 3]), Box("pydantic").get())


if __name__ == "__main__":
    main()