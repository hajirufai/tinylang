"""Tests for the TinyLang lexer."""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from tinylang.lexer import Lexer
from tinylang.tokens import TokenType
from tinylang.errors import LexerError


class TestBasicTokens:
    def test_empty_source(self):
        tokens = Lexer("").tokenize()
        assert len(tokens) == 1
        assert tokens[0].type == TokenType.EOF

    def test_integer(self):
        tokens = Lexer("42").tokenize()
        assert tokens[0].type == TokenType.INTEGER
        assert tokens[0].value == 42

    def test_float(self):
        tokens = Lexer("3.14").tokenize()
        assert tokens[0].type == TokenType.FLOAT
        assert tokens[0].value == 3.14

    def test_scientific_notation(self):
        tokens = Lexer("1e10").tokenize()
        assert tokens[0].type == TokenType.FLOAT
        assert tokens[0].value == 1e10

    def test_string_double_quotes(self):
        tokens = Lexer('"hello"').tokenize()
        assert tokens[0].type == TokenType.STRING
        assert tokens[0].value == "hello"

    def test_string_single_quotes(self):
        tokens = Lexer("'world'").tokenize()
        assert tokens[0].type == TokenType.STRING
        assert tokens[0].value == "world"

    def test_string_escapes(self):
        tokens = Lexer(r'"hello\nworld"').tokenize()
        assert tokens[0].value == "hello\nworld"

    def test_unicode_escape(self):
        tokens = Lexer(r'"caf\u00e9"').tokenize()
        assert tokens[0].value == "café"

    def test_boolean_true(self):
        tokens = Lexer("true").tokenize()
        assert tokens[0].type == TokenType.BOOLEAN
        assert tokens[0].value is True

    def test_boolean_false(self):
        tokens = Lexer("false").tokenize()
        assert tokens[0].type == TokenType.BOOLEAN
        assert tokens[0].value is False

    def test_null(self):
        tokens = Lexer("null").tokenize()
        assert tokens[0].type == TokenType.NULL
        assert tokens[0].value is None

    def test_identifier(self):
        tokens = Lexer("my_var").tokenize()
        assert tokens[0].type == TokenType.IDENTIFIER
        assert tokens[0].value == "my_var"

    def test_underscore_in_number(self):
        tokens = Lexer("1_000_000").tokenize()
        assert tokens[0].type == TokenType.INTEGER
        assert tokens[0].value == 1000000


class TestKeywords:
    @pytest.mark.parametrize("keyword,expected", [
        ("let", TokenType.LET),
        ("const", TokenType.CONST),
        ("fn", TokenType.FN),
        ("return", TokenType.RETURN),
        ("if", TokenType.IF),
        ("else", TokenType.ELSE),
        ("while", TokenType.WHILE),
        ("for", TokenType.FOR),
        ("in", TokenType.IN),
        ("break", TokenType.BREAK),
        ("continue", TokenType.CONTINUE),
        ("try", TokenType.TRY),
        ("catch", TokenType.CATCH),
        ("throw", TokenType.THROW),
        ("import", TokenType.IMPORT),
        ("as", TokenType.AS),
        ("and", TokenType.AND),
        ("or", TokenType.OR),
        ("not", TokenType.NOT),
    ])
    def test_keyword(self, keyword, expected):
        tokens = Lexer(keyword).tokenize()
        assert tokens[0].type == expected


class TestOperators:
    @pytest.mark.parametrize("op,expected", [
        ("+", TokenType.PLUS),
        ("-", TokenType.MINUS),
        ("*", TokenType.STAR),
        ("/", TokenType.SLASH),
        ("%", TokenType.PERCENT),
        ("**", TokenType.POWER),
        ("=", TokenType.ASSIGN),
        ("==", TokenType.EQ),
        ("!=", TokenType.NEQ),
        ("<", TokenType.LT),
        (">", TokenType.GT),
        ("<=", TokenType.LTE),
        (">=", TokenType.GTE),
        ("+=", TokenType.PLUS_ASSIGN),
        ("-=", TokenType.MINUS_ASSIGN),
        ("*=", TokenType.STAR_ASSIGN),
        ("/=", TokenType.SLASH_ASSIGN),
        ("=>", TokenType.ARROW),
        ("|>", TokenType.PIPE),
    ])
    def test_operator(self, op, expected):
        tokens = Lexer(op).tokenize()
        assert tokens[0].type == expected


class TestDelimiters:
    @pytest.mark.parametrize("delim,expected", [
        ("(", TokenType.LPAREN),
        (")", TokenType.RPAREN),
        ("{", TokenType.LBRACE),
        ("}", TokenType.RBRACE),
        ("[", TokenType.LBRACKET),
        ("]", TokenType.RBRACKET),
        (",", TokenType.COMMA),
        (":", TokenType.COLON),
        (";", TokenType.SEMICOLON),
        (".", TokenType.DOT),
    ])
    def test_delimiter(self, delim, expected):
        tokens = Lexer(delim).tokenize()
        assert tokens[0].type == expected


class TestComments:
    def test_single_line_comment(self):
        tokens = Lexer("42 // this is a comment\n43").tokenize()
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert types == [TokenType.INTEGER, TokenType.INTEGER]

    def test_multi_line_comment(self):
        tokens = Lexer("42 /* comment */ 43").tokenize()
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert types == [TokenType.INTEGER, TokenType.INTEGER]


class TestLineTracking:
    def test_line_numbers(self):
        tokens = Lexer("a\nb\nc").tokenize()
        idents = [t for t in tokens if t.type == TokenType.IDENTIFIER]
        assert idents[0].line == 1
        assert idents[1].line == 2
        assert idents[2].line == 3


class TestErrors:
    def test_unterminated_string(self):
        with pytest.raises(LexerError):
            Lexer('"hello').tokenize()

    def test_unexpected_character(self):
        with pytest.raises(LexerError):
            Lexer("@").tokenize()

    def test_unterminated_multiline_comment(self):
        with pytest.raises(LexerError):
            Lexer("/* unterminated").tokenize()


class TestComplexExpressions:
    def test_function_definition(self):
        source = "fn add(a, b) { return a + b }"
        tokens = Lexer(source).tokenize()
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert types == [
            TokenType.FN, TokenType.IDENTIFIER,
            TokenType.LPAREN, TokenType.IDENTIFIER, TokenType.COMMA,
            TokenType.IDENTIFIER, TokenType.RPAREN,
            TokenType.LBRACE, TokenType.RETURN,
            TokenType.IDENTIFIER, TokenType.PLUS, TokenType.IDENTIFIER,
            TokenType.RBRACE,
        ]

    def test_array_literal(self):
        tokens = Lexer("[1, 2, 3]").tokenize()
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        assert types == [
            TokenType.LBRACKET, TokenType.INTEGER, TokenType.COMMA,
            TokenType.INTEGER, TokenType.COMMA, TokenType.INTEGER,
            TokenType.RBRACKET,
        ]
