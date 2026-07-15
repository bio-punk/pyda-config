"""PyDA — Python Dict Annotation.

受限的 Python 字面量子集,用于人类可读、可注释、可调试的配置文件。

子集规则(白名单 AST 节点):
  允许: Dict/List/Tuple/Set/Constant/UnaryOp(UAdd,USub) + 模块层 Expr
  禁止: Name(裸变量)、Assign/Import/Call/BinOp/Attribute/Subscript/推导式/def/class/...

加载方式: check() 校验 → ast.literal_eval() 求值。
"""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path

__version__ = "0.1.0"

__all__ = ["check", "check_many", "load", "DaCheckError", "ALLOWED_NODES"]


# 允许的 AST 节点类型白名单。
# Constant 覆盖 str/int/float/bool/None (Py3.8+)。
# UnaryOp + UAdd/USub 允许写 -1、+2 这样的负正号。
ALLOWED_NODES: frozenset[type[ast.AST]] = frozenset({
    ast.Dict,
    ast.List,
    ast.Tuple,
    ast.Set,
    ast.Constant,
    ast.UnaryOp,
    ast.UAdd,
    ast.USub,
    ast.Expr,
    ast.Module,
})

# Constant 节点允许的值类型(进一步收紧,排除 bytes/complex/Ellipsis)。
_ALLOWED_CONSTANT_TYPES: tuple[type, ...] = (str, int, float, bool, type(None))


class DaCheckError(ValueError):
    """PyDA 文件未通过子集校验。"""


@dataclass
class _Issue:
    line: int
    msg: str

    def __str__(self) -> str:
        return f"line {self.line}: {self.msg}"


def _check_source(src: str, filename: str) -> list[str]:
    """校验源码字符串,返回错误信息列表(空表示通过)。"""
    issues: list[_Issue] = []

    # 关卡 1: 语法解析
    try:
        tree = ast.parse(src, filename=filename)
    except SyntaxError as e:
        return [f"line {e.lineno or 0}: syntax error: {e.msg}"]

    if not tree.body:
        return ["file is empty (no top-level expression)"]

    # 关卡 2: 模块层只允许 Expr(裸表达式)
    for node in tree.body:
        if not isinstance(node, ast.Expr):
            issues.append(_Issue(node.lineno,
                                 f"top-level only allows bare expression, "
                                 f"forbidden {type(node).__name__} statement"))

    # 关卡 3: 节点白名单遍历
    # 只检查"带位置"的节点(有 lineno):真正的语法结构。
    # 跳过操作符(Add/Mult/Eq)和上下文(Load/Store)等无位置子节点。
    for node in ast.walk(tree):
        if isinstance(node, ast.Module):
            continue
        if isinstance(node, ast.Expr):
            continue
        if not hasattr(node, "lineno"):
            continue
        # Name 是最关键的安全闸:禁止一切裸变量引用。
        if isinstance(node, ast.Name):
            issues.append(_Issue(node.lineno,
                                 f"forbidden name '{node.id}', "
                                 f"only literals allowed"))
            continue
        if isinstance(node, ast.Constant):
            if not isinstance(node.value, _ALLOWED_CONSTANT_TYPES):
                issues.append(_Issue(node.lineno,
                                     f"forbidden constant type "
                                     f"{type(node.value).__name__}, "
                                     f"only str/int/float/bool/None"))
            continue
        if type(node) not in ALLOWED_NODES:
            issues.append(_Issue(node.lineno,
                                 f"forbidden node {type(node).__name__}"))

    # 关卡 4: 双保险,白名单通过后再 literal_eval
    if not issues:
        try:
            ast.literal_eval(src)
        except Exception as e:  # noqa: BLE001
            issues.append(_Issue(0, f"literal_eval failed: {e}"))

    return [f"line {i.line}: {i.msg}" if i.line else i.msg for i in issues]


def check(path: str | Path) -> list[str]:
    """校验单个 .da.py 文件。

    返回错误信息列表;为空表示通过子集校验。
    """
    p = Path(path)
    if not p.exists():
        return [f"{p}: file not found"]
    src = p.read_text(encoding="utf-8")
    return _check_source(src, str(p))


def check_many(paths) -> dict[Path, list[str]]:
    """批量校验,返回 {path: errors}。"""
    result = {}
    for path in paths:
        p = Path(path)
        result[p] = check(p)
    return result


def load(path: str | Path):
    """校验通过后返回 literal_eval 的求值结果。

    未通过校验则 raise DaCheckError,错误信息附在异常中。
    """
    p = Path(path)
    errors = check(p)
    if errors:
        raise DaCheckError(
            f"{p} 未通过 PyDA 子集校验:\n  - " + "\n  - ".join(errors)
        )
    src = p.read_text(encoding="utf-8")
    return ast.literal_eval(src)
