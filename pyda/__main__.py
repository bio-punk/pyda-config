"""PyDA 命令行入口。

用法:
  python -m pyda <file.da.py> [file2.da.py ...]
  pyda <file.da.py> [file2.da.py ...]   (pip install 后)
"""

from __future__ import annotations

import sys

from . import check_many


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv

    if not args:
        print("usage: pyda <file.da.py> [file2.da.py ...]")
        print("validate .da.py files against the PyDA literal subset")
        return 2

    results = check_many(args)

    all_ok = True
    for path, errors in results.items():
        if not errors:
            print(f"OK: {path}")
        else:
            all_ok = False
            for e in errors:
                print(f"{path}: {e}", file=sys.stderr)

    if all_ok:
        print(f"passed: {len(results)} file(s) conform to PyDA subset",
              file=sys.stderr)
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
