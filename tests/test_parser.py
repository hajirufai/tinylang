"""Tests for the TinyLang parser."""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from tinylang.lexer import Lexer
from tinylang.parser import Parser
from tinylang.ast_nodes import *
from tinylang.errors import ParseError


def parse(source: str) -> Program:
    tokens = Lexer(source).tokenize()
    return Parser(tokens).parse()


def parse_expr(source: str):
    program = parse(source)
    assert len(program.statements) == 1
    stmt = program.statements[0]
    assert isinstance(stmt, ExpressionStatement)
    return stmt.expression


class TestLiterals:
    def test_integer(self):
        expr = parse_expr("42")
        assert isinstance(expr, IntegerLiteral)
        assert expr.value == 42

    def test_float(self):
        expr = parse_expr("3.14")
        assert isinstance(expr, FloatLiteral)
        assert expr.value == 3.14

    def test_string(self):
        expr = parse_expr('"hello"')
        assert isinstance(expr, StringLiteral)
        assert expr.value == "hello"

    def test_boolean_true(self):
        expr = parse_expr("true")
        assert isinstance(expr, BooleanLiteral)
        assert expr.value is True

    def test_null(self):
        expr = parse_expr("null")
        assert isinstance(expr, NullLiteral)

    def test_array(self):
        expr = parse_expr("[1, 2, 3]")
        assert isinstance(expr, ArrayLiteral)
        assert len(expr.elements) == 3

    def test_dict(self):
        expr = parse_expr('{"a": 1, "b": 2}')
        assert isinstance(expr, DictLiteral)
        assert len(expr.pairs) == 2

    def test_empty_array(self):
        expr = parse_expr("[]")
        assert isinstance(expr, ArrayLiteral)
        assert len(expr.elements) == 0

    def test_empty_dict(self):
        expr = parse_expr("{}")
        assert isinstance(expr, DictLiteral)
        assert len(expr.pairs) == 0


class TestExpressions:
    def test_binary_add(self):
        expr = parse_expr("1 + 2")
        assert isinstance(expr, BinaryOp)
        assert expr.op == "+"
        assert isinstance(expr.left, IntegerLiteral)
        assert isinstance(expr.right, IntegerLiteral)

    def test_precedence_mul_over_add(self):
        expr = parse_expr("1 + 2 * 3")
        assert isinstance(expr, BinaryOp)
        assert expr.op == "+"
        assert isinstance(expr.right, BinaryOp)
        assert expr.right.op == "*"

    def test_precedence_power(self):
        expr = parse_expr("2 ** 3 ** 2")
        assert isinstance(expr, BinaryOp)
        assert expr.op == "**"
        # Right-associative
        assert isinstance(expr.right, BinaryOp)
        assert expr.right.op == "**"

    def test_unary_minus(self):
        expr = parse_expr("-5")
        assert isinstance(expr, UnaryOp)
        assert expr.op == "-"

    def test_comparison(self):
        expr = parse_expr("a > b")
        assert isinstance(expr, ComparisonOp)
        assert expr.op == ">"

    def test_logical_and(self):
        expr = parse_expr("a and b")
        assert isinstance(expr, LogicalOp)
        assert expr.op == "and"

    def test_logical_or(self):
        expr = parse_expr("a or b")
        assert isinstance(expr, LogicalOp)
        assert expr.op == "or"

    def test_logical_not(self):
        expr = parse_expr("not true")
        assert isinstance(expr, UnaryOp)
        assert expr.op == "not"

    def test_parenthesized(self):
        expr = parse_expr("(1 + 2) * 3")
        assert isinstance(expr, BinaryOp)
        assert expr.op == "*"
        assert isinstance(expr.left, BinaryOp)

    def test_call_expression(self):
        expr = parse_expr("foo(1, 2)")
        assert isinstance(expr, CallExpression)
        assert isinstance(expr.callee, Identifier)
        assert len(expr.arguments) == 2

    def test_index_expression(self):
        expr = parse_expr("arr[0]")
        assert isinstance(expr, IndexExpression)

    def test_dot_expression(self):
        expr = parse_expr("obj.name")
        assert isinstance(expr, DotExpression)
        assert expr.attribute == "name"

    def test_pipe_expression(self):
        expr = parse_expr("x |> foo")
        assert isinstance(expr, PipeExpression)

    def test_assignment(self):
        expr = parse_expr("x = 5")
        assert isinstance(expr, Assignment)
        assert isinstance(expr.target, Identifier)

    def test_compound_assignment(self):
        expr = parse_expr("x += 5")
        assert isinstance(expr, CompoundAssignment)
        assert expr.op == "+="

    def test_index_assignment(self):
        expr = parse_expr("arr[0] = 5")
        assert isinstance(expr, IndexAssignment)

    def test_chained_calls(self):
        expr = parse_expr("foo()(1)")
        assert isinstance(expr, CallExpression)
        assert isinstance(expr.callee, CallExpression)

    def test_chained_index(self):
        expr = parse_expr("a[0][1]")
        assert isinstance(expr, IndexExpression)
        assert isinstance(expr.obj, IndexExpression)


class TestStatements:
    def test_let_declaration(self):
        program = parse("let x = 42")
        assert len(program.statements) == 1
        stmt = program.statements[0]
        assert isinstance(stmt, LetDeclaration)
        assert stmt.name == "x"
        assert not stmt.is_const

    def test_const_declaration(self):
        program = parse("const X = 42")
        stmt = program.statements[0]
        assert isinstance(stmt, LetDeclaration)
        assert stmt.is_const

    def test_function_declaration(self):
        program = parse("fn foo(a, b) { return a + b }")
        stmt = program.statements[0]
        assert isinstance(stmt, FunctionDeclaration)
        assert stmt.name == "foo"
        assert stmt.params == ["a", "b"]
        assert len(stmt.body) == 1

    def test_if_statement(self):
        program = parse("if true { 1 }")
        stmt = program.statements[0]
        assert isinstance(stmt, IfStatement)
        assert len(stmt.then_body) == 1
        assert len(stmt.else_body) == 0

    def test_if_else(self):
        program = parse("if true { 1 } else { 2 }")
        stmt = program.statements[0]
        assert isinstance(stmt, IfStatement)
        assert len(stmt.then_body) == 1
        assert len(stmt.else_body) == 1

    def test_while_loop(self):
        program = parse("while true { break }")
        stmt = program.statements[0]
        assert isinstance(stmt, WhileStatement)

    def test_for_loop(self):
        program = parse("for i in range(10) { print(i) }")
        stmt = program.statements[0]
        assert isinstance(stmt, ForStatement)
        assert stmt.variable == "i"

    def test_try_catch(self):
        program = parse("try { throw 1 } catch e { print(e) }")
        stmt = program.statements[0]
        assert isinstance(stmt, TryCatchStatement)
        assert stmt.catch_var == "e"

    def test_return_value(self):
        program = parse("return 42")
        stmt = program.statements[0]
        assert isinstance(stmt, ReturnStatement)
        assert isinstance(stmt.value, IntegerLiteral)

    def test_return_no_value(self):
        program = parse("return\n")
        stmt = program.statements[0]
        assert isinstance(stmt, ReturnStatement)
        assert stmt.value is None

    def test_import(self):
        program = parse('import "math" as m')
        stmt = program.statements[0]
        assert isinstance(stmt, ImportStatement)
        assert stmt.module == "math"
        assert stmt.alias == "m"


class TestArrowFunctions:
    def test_arrow_single_param(self):
        expr = parse_expr("(x) => x * 2")
        assert isinstance(expr, ArrowFunction)
        assert expr.params == ["x"]

    def test_arrow_no_params(self):
        expr = parse_expr("() => 42")
        assert isinstance(expr, ArrowFunction)
        assert expr.params == []

    def test_arrow_multi_params(self):
        expr = parse_expr("(a, b) => a + b")
        assert isinstance(expr, ArrowFunction)
        assert expr.params == ["a", "b"]


class TestAnonymousFunctions:
    def test_anonymous_fn(self):
        expr = parse_expr("fn(x) { return x }")
        assert isinstance(expr, FunctionDeclaration)
        assert expr.name == "<anonymous>"
        assert expr.params == ["x"]


class TestDefaultParams:
    def test_default_param(self):
        program = parse("fn foo(a, b = 10) { return a + b }")
        stmt = program.statements[0]
        assert isinstance(stmt, FunctionDeclaration)
        assert stmt.defaults[0] is None
        assert isinstance(stmt.defaults[1], IntegerLiteral)


class TestErrors:
    def test_unexpected_token(self):
        with pytest.raises(ParseError):
            parse("let = 5")

    def test_missing_closing_brace(self):
        with pytest.raises(ParseError):
            parse("if true { 1")

    def test_missing_closing_paren(self):
        with pytest.raises(ParseError):
            parse("foo(1, 2")
