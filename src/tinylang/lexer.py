"""Lexer/Tokenizer for TinyLang.

Converts source code into a stream of tokens using a single-pass scanner.
Handles string escapes, multi-character operators, comments, and line tracking.
"""

from .tokens import Token, TokenType, KEYWORDS
from .errors import LexerError


class Lexer:
    """Tokenizes TinyLang source code."""

    def __init__(self, source: str, filename: str = "<stdin>"):
        self.source = source
        self.filename = filename
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens: list[Token] = []

    def error(self, message: str) -> LexerError:
        return LexerError(message, self.line, self.column)

    def peek(self) -> str | None:
        if self.pos < len(self.source):
            return self.source[self.pos]
        return None

    def peek_next(self) -> str | None:
        if self.pos + 1 < len(self.source):
            return self.source[self.pos + 1]
        return None

    def advance(self) -> str:
        ch = self.source[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return ch

    def match(self, expected: str) -> bool:
        if self.pos < len(self.source) and self.source[self.pos] == expected:
            self.advance()
            return True
        return False

    def add_token(self, token_type: TokenType, value=None):
        self.tokens.append(Token(token_type, value, self.line, self.column))

    def skip_whitespace(self):
        while self.pos < len(self.source) and self.source[self.pos] in " \t\r":
            self.advance()

    def skip_comment(self):
        if self.pos < len(self.source) and self.source[self.pos] == "/":
            if self.peek_next() == "/":
                # Single-line comment
                while self.pos < len(self.source) and self.source[self.pos] != "\n":
                    self.advance()
                return True
            elif self.peek_next() == "*":
                # Multi-line comment
                self.advance()  # skip /
                self.advance()  # skip *
                depth = 1
                while self.pos < len(self.source) and depth > 0:
                    if self.source[self.pos] == "/" and self.peek_next() == "*":
                        depth += 1
                        self.advance()
                    elif self.source[self.pos] == "*" and self.peek_next() == "/":
                        depth -= 1
                        self.advance()
                    self.advance()
                if depth > 0:
                    raise self.error("Unterminated multi-line comment")
                return True
        return False

    def read_string(self, quote: str) -> str:
        result = []
        escape_map = {
            "n": "\n", "t": "\t", "r": "\r",
            "\\": "\\", "'": "'", '"': '"',
            "0": "\0",
        }
        while self.pos < len(self.source):
            ch = self.advance()
            if ch == "\\":
                if self.pos >= len(self.source):
                    raise self.error("Unterminated string escape")
                esc = self.advance()
                if esc in escape_map:
                    result.append(escape_map[esc])
                elif esc == "u":
                    # Unicode escape \uXXXX
                    hex_str = ""
                    for _ in range(4):
                        if self.pos >= len(self.source):
                            raise self.error("Incomplete unicode escape")
                        hex_str += self.advance()
                    try:
                        result.append(chr(int(hex_str, 16)))
                    except ValueError:
                        raise self.error(f"Invalid unicode escape: \\u{hex_str}")
                else:
                    raise self.error(f"Unknown escape sequence: \\{esc}")
            elif ch == quote:
                return "".join(result)
            elif ch == "\n":
                raise self.error("Unterminated string (newline in string)")
            else:
                result.append(ch)
        raise self.error("Unterminated string")

    def read_number(self, first_char: str) -> Token:
        start_col = self.column - 1
        num_str = first_char
        is_float = False

        # Integer part
        while self.pos < len(self.source) and (self.source[self.pos].isdigit() or self.source[self.pos] == "_"):
            ch = self.advance()
            if ch != "_":
                num_str += ch

        # Decimal part
        if self.pos < len(self.source) and self.source[self.pos] == ".":
            next_ch = self.peek_next()
            if next_ch is not None and next_ch.isdigit():
                is_float = True
                num_str += self.advance()  # the dot
                while self.pos < len(self.source) and (self.source[self.pos].isdigit() or self.source[self.pos] == "_"):
                    ch = self.advance()
                    if ch != "_":
                        num_str += ch

        # Scientific notation
        if self.pos < len(self.source) and self.source[self.pos] in "eE":
            is_float = True
            num_str += self.advance()
            if self.pos < len(self.source) and self.source[self.pos] in "+-":
                num_str += self.advance()
            if self.pos >= len(self.source) or not self.source[self.pos].isdigit():
                raise self.error("Invalid number: expected digit after exponent")
            while self.pos < len(self.source) and self.source[self.pos].isdigit():
                num_str += self.advance()

        if is_float:
            return Token(TokenType.FLOAT, float(num_str), self.line, start_col)
        else:
            return Token(TokenType.INTEGER, int(num_str), self.line, start_col)

    def read_identifier(self, first_char: str) -> Token:
        start_col = self.column - 1
        ident = first_char

        while self.pos < len(self.source) and (self.source[self.pos].isalnum() or self.source[self.pos] == "_"):
            ident += self.advance()

        # Check keywords
        if ident in KEYWORDS:
            token_type = KEYWORDS[ident]
            if token_type == TokenType.TRUE:
                return Token(TokenType.BOOLEAN, True, self.line, start_col)
            elif token_type == TokenType.FALSE:
                return Token(TokenType.BOOLEAN, False, self.line, start_col)
            elif token_type == TokenType.NULL:
                return Token(TokenType.NULL, None, self.line, start_col)
            return Token(token_type, ident, self.line, start_col)

        return Token(TokenType.IDENTIFIER, ident, self.line, start_col)

    def tokenize(self) -> list[Token]:
        """Tokenize the entire source code and return a list of tokens."""
        while self.pos < len(self.source):
            self.skip_whitespace()

            if self.pos >= len(self.source):
                break

            # Skip comments
            if self.skip_comment():
                continue

            ch = self.source[self.pos]
            start_line = self.line
            start_col = self.column

            # Newlines
            if ch == "\n":
                self.advance()
                self.tokens.append(Token(TokenType.NEWLINE, "\\n", start_line, start_col))
                continue

            # Strings
            if ch in ('"', "'"):
                self.advance()
                value = self.read_string(ch)
                self.tokens.append(Token(TokenType.STRING, value, start_line, start_col))
                continue

            # Numbers
            if ch.isdigit():
                self.advance()
                self.tokens.append(self.read_number(ch))
                continue

            # Identifiers and keywords
            if ch.isalpha() or ch == "_":
                self.advance()
                self.tokens.append(self.read_identifier(ch))
                continue

            # Two-character operators
            self.advance()

            if ch == "+" and self.match("="):
                self.tokens.append(Token(TokenType.PLUS_ASSIGN, "+=", start_line, start_col))
            elif ch == "-" and self.match("="):
                self.tokens.append(Token(TokenType.MINUS_ASSIGN, "-=", start_line, start_col))
            elif ch == "*" and self.match("*"):
                self.tokens.append(Token(TokenType.POWER, "**", start_line, start_col))
            elif ch == "*" and self.match("="):
                self.tokens.append(Token(TokenType.STAR_ASSIGN, "*=", start_line, start_col))
            elif ch == "/" and self.match("="):
                self.tokens.append(Token(TokenType.SLASH_ASSIGN, "/=", start_line, start_col))
            elif ch == "=" and self.match(">"):
                self.tokens.append(Token(TokenType.ARROW, "=>", start_line, start_col))
            elif ch == "=" and self.match("="):
                self.tokens.append(Token(TokenType.EQ, "==", start_line, start_col))
            elif ch == "!" and self.match("="):
                self.tokens.append(Token(TokenType.NEQ, "!=", start_line, start_col))
            elif ch == "<" and self.match("="):
                self.tokens.append(Token(TokenType.LTE, "<=", start_line, start_col))
            elif ch == ">" and self.match("="):
                self.tokens.append(Token(TokenType.GTE, ">=", start_line, start_col))
            elif ch == "|" and self.match(">"):
                self.tokens.append(Token(TokenType.PIPE, "|>", start_line, start_col))
            # Single-character tokens
            elif ch == "+":
                self.tokens.append(Token(TokenType.PLUS, "+", start_line, start_col))
            elif ch == "-":
                self.tokens.append(Token(TokenType.MINUS, "-", start_line, start_col))
            elif ch == "*":
                self.tokens.append(Token(TokenType.STAR, "*", start_line, start_col))
            elif ch == "/":
                self.tokens.append(Token(TokenType.SLASH, "/", start_line, start_col))
            elif ch == "%":
                self.tokens.append(Token(TokenType.PERCENT, "%", start_line, start_col))
            elif ch == "=":
                self.tokens.append(Token(TokenType.ASSIGN, "=", start_line, start_col))
            elif ch == "<":
                self.tokens.append(Token(TokenType.LT, "<", start_line, start_col))
            elif ch == ">":
                self.tokens.append(Token(TokenType.GT, ">", start_line, start_col))
            elif ch == "(":
                self.tokens.append(Token(TokenType.LPAREN, "(", start_line, start_col))
            elif ch == ")":
                self.tokens.append(Token(TokenType.RPAREN, ")", start_line, start_col))
            elif ch == "{":
                self.tokens.append(Token(TokenType.LBRACE, "{", start_line, start_col))
            elif ch == "}":
                self.tokens.append(Token(TokenType.RBRACE, "}", start_line, start_col))
            elif ch == "[":
                self.tokens.append(Token(TokenType.LBRACKET, "[", start_line, start_col))
            elif ch == "]":
                self.tokens.append(Token(TokenType.RBRACKET, "]", start_line, start_col))
            elif ch == ",":
                self.tokens.append(Token(TokenType.COMMA, ",", start_line, start_col))
            elif ch == ":":
                self.tokens.append(Token(TokenType.COLON, ":", start_line, start_col))
            elif ch == ";":
                self.tokens.append(Token(TokenType.SEMICOLON, ";", start_line, start_col))
            elif ch == ".":
                self.tokens.append(Token(TokenType.DOT, ".", start_line, start_col))
            else:
                raise self.error(f"Unexpected character: {ch!r}")

        self.tokens.append(Token(TokenType.EOF, None, self.line, self.column))
        return self.tokens
