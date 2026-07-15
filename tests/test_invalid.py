"""PyDA 非法写法测试:各种应被拒收的子集违规。

每条是一个独立的非法源码片段,_check_source 应返回非空错误列表。
运行: python tests/test_invalid.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# 确保 UTF-8 输出(Windows GBK 终端兼容)
for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8")

# 让脚本能直接 import 已安装的 pyda
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pyda import _check_source  # type: ignore  # noqa: E402
from pyda import check, load  # noqa: E402

INVALID_CASES = [
    ('HOST = "login01"', "assignment"),
    ("import os", "import"),
    ('{"a": len([1, 2])}', "function call"),
    ('{"a": my_var}', "bare name"),
    ('config["b"]', "subscript"),
    ("a.b", "attribute"),
    ("1 + 2", "binary op"),
    ("True and False", "bool op"),
    ("1 == 1", "compare"),
    ("[x for x in range(3)]", "list comprehension"),
    ("{k: 1 for k in [1,2]}", "dict comprehension"),
    ("(y := 1)", "walrus"),
    ("def f(): pass", "def statement"),
    ("(lambda: 1)", "lambda"),
    ('b"data"', "bytes constant"),
]


def main() -> int:
    failures = []
    for i, (src, desc) in enumerate(INVALID_CASES, 1):
        errors = _check_source(src, f"<case {i}>")
        if not errors:
            failures.append((i, desc, src))
            print(f"FAIL [{desc}] NOT rejected, src: {src}")
        else:
            print(f"OK   [{desc}] rejected: {errors[0]}")

    # 合法文件应能通过 check + load
    valid = Path(__file__).resolve().parent / "test_valid.da.py"
    if check(valid):
        failures.append((0, "valid file rejected", str(valid)))
        print(f"FAIL [valid file] rejected: {check(valid)}")
    else:
        cfg = load(valid)
        print(f"OK   [valid file] loaded: "
              f"{len(cfg['nested']['partitions'])} partitions")

    if failures:
        print(f"\n{len(failures)} case(s) failed", file=sys.stderr)
        return 1
    print(f"\nall {len(INVALID_CASES)} invalid cases rejected, "
          f"valid file loaded", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
