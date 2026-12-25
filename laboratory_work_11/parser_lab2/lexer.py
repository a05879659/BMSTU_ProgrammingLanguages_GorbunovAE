from tokens import Token

KEYWORDS = {"если", "иначе", "пока", "возврат", "функция", "истина", "ложь", "программа",
            "печать", "целое", "цел", "вещ", "вещественное", "строка"}
TYPES = {"целое", "цел", "вещ", "вещественное", "строка"}
PUNCT = set(";:,{}")
SINGLE = set("+-*/%=<>!(){}[],;.:")
DOUBLE = {"==", "!=", "<=", ">=", "+=", "-=", "&&", "||", "++"}

class Lexer:
    def __init__(self, source: str):
        self.src = source
        self.pos = 0
        self.line = 1
        self.col = 1

    def advance(self) -> str:
        ch = self.src[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def peek(self, offset: int = 0) -> str:
        i = self.pos + offset
        return self.src[i] if i < len(self.src) else ""

    def tokenize(self) -> list[Token]:
        tokens = []
        while self.pos < len(self.src):
            ch = self.peek()
            if ch.isspace():
                self.advance()
            elif ch == "#" or (ch == "/" and self.peek(1) == "/"):
                self.skip_line_comment()
            elif ch == "/" and self.peek(1) == "*":
                self.skip_block_comment()
            elif ch.isdigit() or (ch == "." and self.peek(1).isdigit()):
                tokens.append(self.read_number())
            elif ch.isalpha() or ch == "_":
                tokens.append(self.read_identifier())
            elif ch == '"':
                tokens.append(self.read_string())
            elif ch in SINGLE or ch + self.peek(1) in DOUBLE:
                tokens.append(self.read_operator())
            else:
                raise LexError(f"недопустимый символ {ch}", self.line, self.col)
        tokens.append(Token("EOF", "", self.line, self.col))
        self.check_keyword_names(tokens)
        return tokens

    def skip_line_comment(self):
        while self.peek() not in ("", "\n"):
            self.advance()

    def skip_block_comment(self):
        line, col = self.line, self.col
        self.advance(); self.advance()
        # символы /*
        while self.peek() != "":
            if self.peek() == "*" and self.peek(1) == "/":
                self.advance(); self.advance()
                return
            self.advance()
        raise LexError("незакрытый блочный комментарий", line, col)

    def read_operator(self) -> Token:
        line, col = self.line, self.col
        one = self.advance()
        two = one + self.peek()
        if two in DOUBLE:
            self.advance()
            return Token("OP", two, line, col)
        return Token("SEP" if one in PUNCT else "OP", one, line, col)

    def read_number(self) -> Token:
        line, col, start = self.line, self.col, self.pos
        if self.peek() == "0" and self.peek(1) in ("x", "X", "b", "B"):
            prefix = self.advance() + self.advance()
            digits = "0123456789abcdefABCDEF" if prefix.lower() == "0x" else "01"
            if not self.peek() or self.peek() not in digits:
                raise LexError(f"ожидаются цифры после {prefix!r}", line, col)
            while self.peek() and self.peek() in digits:
                self.advance()
        else:
            while self.peek().isdigit():
                self.advance()
            if self.peek() == "." and self.peek(1).isdigit():
                self.advance()
                while self.peek().isdigit():
                    self.advance()
            if self.peek() in ("e", "E"):
                self.advance()
                if self.peek() in ("+", "-"):
                    self.advance()
                if not self.peek().isdigit():
                    raise LexError("ожидаются цифры в экспоненте", self.line, self.col)
                while self.peek().isdigit():
                    self.advance()
        lexeme = self.src[start:self.pos]
        kind = "FLOAT" if lexeme[:2].lower() != "0x" and any(c in ".eE" for c in lexeme) else "INT"
        return Token(kind, lexeme, line, col)

    def read_identifier(self) -> Token:
        line, col, start = self.line, self.col, self.pos
        while self.peek().isalnum() or self.peek() == "_":
            self.advance()
        lexeme = self.src[start:self.pos]
        kind = "KW" if lexeme.lower() in KEYWORDS else "ID"
        return Token(kind, lexeme, line, col)

    def read_string(self) -> Token:
        line, col = self.line, self.col
        self.advance()
        parts = []
        escapes = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}
        while True:
            ch = self.peek()
            if ch == "":
                raise LexError("незакрытый строковый литерал", line, col)
            if ch == "\n":
                raise LexError("перевод строки внутри литерала", self.line, self.col)
            if ch == '"':
                self.advance()
                return Token("STR", "".join(parts), line, col)
            if ch == "\\":
                slash_line, slash_col = self.line, self.col
                self.advance()
                esc = self.peek()
                if esc not in escapes:
                    raise LexError(f"неизвестная escape-последовательность \\{esc}",
                                   slash_line, slash_col)
                parts.append(escapes[esc])
                self.advance()
            else:
                parts.append(self.advance())
        
    def check_keyword_names(self, tokens):
        for tok, nxt in zip(tokens, tokens[1:]):
            if tok.type != "KW" or tok.value.lower() in TYPES:
                continue
            word = tok.value.lower()
            used_as_name = nxt.value in (":", "=", "+=", "-=") and nxt.type in ("OP", "SEP")
            incremented = (nxt.value == "++" and nxt.line == tok.line
                           and word not in ("возврат", "программа", "иначе"))
            if used_as_name or incremented:
                raise LexError(f"ключевое слово {tok.value!r} использовано как имя переменной",
                               tok.line, tok.col)
            if word == "функция" and nxt.type == "KW":
                raise LexError(f"ключевое слово {nxt.value!r} использовано как имя функции",
                               nxt.line, nxt.col)

class LexError(Exception):
    def __init__(self, msg, line, col):
        super().__init__(msg)
        self.msg = msg
        self.line = line
        self.col = col

    def where(self):
        return f"[{self.line}:{self.col}]"

    def __str__(self):
        return f"LexError {self.where()}: {self.msg}"


def tokenize(src: str) -> list[Token]:
    """Интерфейс для парсера. Вариант 7: регистр ключевых слов не важен."""
    tokens = Lexer(src).tokenize()
    for tok, nxt in zip(tokens, tokens[1:]):
        last_word = nxt.type == "EOF" and tok.value.lower() == "конец"
        if tok.type == "KW" or last_word:
            tok.value = tok.value.lower()
    return tokens
