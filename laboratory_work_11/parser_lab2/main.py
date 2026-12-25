import sys
from pathlib import Path

from tokens import Token
from lexer import Lexer, LexError, tokenize
from parser import Parser, ParseError

SEPARATOR = "—"


def print_token_table(tokens: list[Token]) -> None:
    """Печатает таблицу токенов в выровненном виде."""
    header = f"{'№':>4}  {'Тип':<8}  {'Значение':<30}  {'Строка':>6}  {'Столбец':>7}"
    print(header)
    print(SEPARATOR * len(header))
    for number, token in enumerate(tokens, start=1):
        print(
            f"{number:>4}  {token.type:<8}  {token.value:<30}  "
            f"{token.line:>6}  {token.col:>7}"
        )

def dump(node, indent=0):
    pad = "  " * indent
    k = node.kind
    if k == "Число":
        print(f"{pad}Число[{node.value}]")
    elif k == "Строка":
        print(f"{pad}Строка[{node.value}]")
    elif k == "Имя":
        print(f"{pad}Имя[{node.name}]")
    elif k == "БинОп":
        print(f"{pad}БинОп[{node.op}]")
        dump(node.l, indent + 1)
        dump(node.r, indent + 1)
    elif k == "УнОп":
        print(f"{pad}УнОп[{node.op}]")
        dump(node.operand, indent + 1)
    elif k == "Программа":
        print(f"{pad}Программа[{node.name}]")
        for s in node.body:
            dump(s, indent + 1)
    elif k == "Объявл":
        print(f"{pad}Объявл[{node.name} : {node.typ}]")
        if node.init is not None:
            dump(node.init, indent + 1)
    elif k == "Присв":
        print(f"{pad}Присв[{node.name} {node.op}]")
        dump(node.expr, indent + 1)
    elif k == "Если":
        print(f"{pad}Если")
        dump(node.cond, indent + 1)
        for s in node.then:
            dump(s, indent + 1)
        if node.els:
            print(f"{pad}иначе")
            for s in node.els:
                dump(s, indent + 1)
    elif k == "Пока":
        print(f"{pad}Пока")
        dump(node.cond, indent + 1)
        for s in node.body:
            dump(s, indent + 1)
    elif k == "Печать":
        print(f"{pad}Печать")
        for a in node.args:
            dump(a, indent + 1)
    elif k == "Возврат":
        print(f"{pad}Возврат")
        if node.expr is not None:
            dump(node.expr, indent + 1)
    elif k == "Блок":
        print(f"{pad}Блок")
        for s in node.body:
            dump(s, indent + 1)
    else:
        print(f"{pad}{k}")


source_path = Path(sys.argv[1] if len(sys.argv) > 1 else "programm.bmstu")

try:
    source = source_path.read_text(encoding="utf-8")
    print(source_path)
    print(source)
    tokens = Lexer(source).tokenize()
    print_token_table(tokens)
    tree = Parser(tokenize(source)).parse_program()
    print()
    dump(tree)
except OSError as error:
    print(f"Ошибка чтения файла: {error}", file=sys.stderr)
except (LexError, ParseError) as error:
    print(error, file=sys.stderr)
