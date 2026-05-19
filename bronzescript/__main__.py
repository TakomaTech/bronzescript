import sys

from .interpreter import BronzeScriptInterpreter, InterpreterError


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python -m bronzescript <script.brnz>")
        return 1

    path = sys.argv[1]
    try:
        with open(path, "r", encoding="utf-8") as handle:
            source = handle.read()
    except FileNotFoundError:
        print(f"BronzeScript error: file not found: {path}")
        return 1

    try:
        interpreter = BronzeScriptInterpreter()
        interpreter.run(source)
    except InterpreterError as exc:
        print(f"BronzeScript error: {exc}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
