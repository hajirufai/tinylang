"""Tests for the TinyLang interpreter."""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from tinylang.lexer import Lexer
from tinylang.parser import Parser
from tinylang.interpreter import Interpreter
from tinylang.errors import (
    RuntimeError as TLRuntime, TypeError as TLType,
    NameError as TLName, DivisionByZeroError,
    IndexError as TLIndex,
)


def run(source: str):
    """Helper to run TinyLang code and return the result."""
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    program = parser.parse()
    interp = Interpreter()
    return interp.run(program)


def run_with_output(source: str) -> tuple:
    """Run code and capture print output."""
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    program = parser.parse()
    interp = Interpreter()

    import io
    from contextlib import redirect_stdout
    f = io.StringIO()
    with redirect_stdout(f):
        result = interp.run(program)
    return result, f.getvalue()


class TestArithmetic:
    def test_addition(self):
        assert run("1 + 2") == 3

    def test_subtraction(self):
        assert run("10 - 3") == 7

    def test_multiplication(self):
        assert run("4 * 5") == 20

    def test_division(self):
        assert run("10 / 3") == pytest.approx(3.333, rel=1e-2)

    def test_modulo(self):
        assert run("10 % 3") == 1

    def test_power(self):
        assert run("2 ** 10") == 1024

    def test_precedence(self):
        assert run("2 + 3 * 4") == 14

    def test_parentheses(self):
        assert run("(2 + 3) * 4") == 20

    def test_unary_minus(self):
        assert run("-5") == -5

    def test_float_arithmetic(self):
        assert run("1.5 + 2.5") == 4.0

    def test_integer_division(self):
        assert run("10 / 2") == 5.0

    def test_division_by_zero(self):
        with pytest.raises(DivisionByZeroError):
            run("1 / 0")


class TestStrings:
    def test_concatenation(self):
        assert run('"hello" + " " + "world"') == "hello world"

    def test_repetition(self):
        assert run('"ab" * 3') == "ababab"

    def test_string_number_concat(self):
        assert run('"age: " + 25') == "age: 25"

    def test_string_length(self):
        _, output = run_with_output('print(len("hello"))')
        assert output.strip() == "5"

    def test_string_methods(self):
        assert run('"HELLO".lower()') == "hello"
        assert run('"hello".upper()') == "HELLO"
        assert run('"  hello  ".strip()') == "hello"


class TestVariables:
    def test_let(self):
        assert run("let x = 42\nx") == 42

    def test_reassign(self):
        assert run("let x = 1\nx = 2\nx") == 2

    def test_const(self):
        with pytest.raises(TLRuntime):
            run("const X = 1\nX = 2")

    def test_undefined(self):
        with pytest.raises(TLName):
            run("x")

    def test_compound_assign(self):
        assert run("let x = 10\nx += 5\nx") == 15
        assert run("let x = 10\nx -= 3\nx") == 7
        assert run("let x = 10\nx *= 2\nx") == 20


class TestComparisons:
    def test_equal(self):
        assert run("1 == 1") is True

    def test_not_equal(self):
        assert run("1 != 2") is True

    def test_less_than(self):
        assert run("1 < 2") is True

    def test_greater_than(self):
        assert run("2 > 1") is True

    def test_less_equal(self):
        assert run("1 <= 1") is True

    def test_greater_equal(self):
        assert run("2 >= 1") is True

    def test_string_equality(self):
        assert run('"abc" == "abc"') is True

    def test_null_comparison(self):
        assert run("null == null") is True
        assert run("null != 1") is True


class TestLogical:
    def test_and_true(self):
        assert run("true and true") is True

    def test_and_false(self):
        assert run("true and false") is False

    def test_or_true(self):
        assert run("false or true") is True

    def test_or_false(self):
        assert run("false or false") is False

    def test_not(self):
        assert run("not true") is False
        assert run("not false") is True

    def test_short_circuit_and(self):
        # Should not raise because of short circuit
        assert run("false and (1 / 0)") is False

    def test_short_circuit_or(self):
        assert run("true or (1 / 0)") is True


class TestControlFlow:
    def test_if_true(self):
        _, output = run_with_output('if true { print("yes") }')
        assert output.strip() == "yes"

    def test_if_false(self):
        _, output = run_with_output('if false { print("yes") } else { print("no") }')
        assert output.strip() == "no"

    def test_if_else_if(self):
        code = """
let x = 2
if x == 1 { print("one") } else if x == 2 { print("two") } else { print("other") }
"""
        _, output = run_with_output(code)
        assert output.strip() == "two"

    def test_while_loop(self):
        code = """
let sum = 0
let i = 0
while i < 5 {
    sum += i
    i += 1
}
sum
"""
        assert run(code) == 10

    def test_for_loop(self):
        code = """
let sum = 0
for i in range(5) {
    sum += i
}
sum
"""
        assert run(code) == 10

    def test_break(self):
        code = """
let sum = 0
for i in range(100) {
    if i >= 5 { break }
    sum += i
}
sum
"""
        assert run(code) == 10

    def test_continue(self):
        code = """
let sum = 0
for i in range(10) {
    if i % 2 == 0 { continue }
    sum += i
}
sum
"""
        assert run(code) == 25

    def test_for_string(self):
        code = """
let chars = []
for ch in "abc" {
    push(chars, ch)
}
chars
"""
        assert run(code) == ["a", "b", "c"]


class TestFunctions:
    def test_basic_function(self):
        code = """
fn add(a, b) {
    return a + b
}
add(3, 4)
"""
        assert run(code) == 7

    def test_implicit_return_null(self):
        code = """
fn noop() {}
noop()
"""
        assert run(code) is None

    def test_recursion(self):
        code = """
fn factorial(n) {
    if n <= 1 { return 1 }
    return n * factorial(n - 1)
}
factorial(5)
"""
        assert run(code) == 120

    def test_default_params(self):
        code = """
fn greet(name, greeting = "Hello") {
    return greeting + ", " + name
}
greet("Haji")
"""
        assert run(code) == "Hello, Haji"

    def test_default_params_override(self):
        code = """
fn greet(name, greeting = "Hello") {
    return greeting + ", " + name
}
greet("Haji", "Hi")
"""
        assert run(code) == "Hi, Haji"

    def test_closure(self):
        code = """
fn make_counter() {
    let count = 0
    fn inc() {
        count = count + 1
        return count
    }
    return inc
}
let c = make_counter()
c()
c()
c()
"""
        assert run(code) == 3

    def test_higher_order(self):
        code = """
fn apply(f, x) { return f(x) }
fn double(x) { return x * 2 }
apply(double, 5)
"""
        assert run(code) == 10

    def test_anonymous_function(self):
        code = """
let double = fn(x) { return x * 2 }
double(5)
"""
        assert run(code) == 10

    def test_arrow_function(self):
        code = """
let double = (x) => x * 2
double(5)
"""
        assert run(code) == 10

    def test_max_recursion(self):
        code = """
fn infinite(n) {
    return infinite(n + 1)
}
infinite(0)
"""
        with pytest.raises(TLRuntime, match="call depth"):
            run(code)


class TestArrays:
    def test_create(self):
        assert run("[1, 2, 3]") == [1, 2, 3]

    def test_index(self):
        assert run("[10, 20, 30][1]") == 20

    def test_negative_index(self):
        assert run("[10, 20, 30][-1]") == 30

    def test_index_out_of_range(self):
        with pytest.raises(TLIndex):
            run("[1, 2][5]")

    def test_push_pop(self):
        code = """
let arr = [1, 2]
push(arr, 3)
pop(arr)
arr
"""
        assert run(code) == [1, 2]

    def test_array_concat(self):
        assert run("[1, 2] + [3, 4]") == [1, 2, 3, 4]

    def test_array_multiply(self):
        assert run("[0] * 3") == [0, 0, 0]

    def test_index_assign(self):
        code = """
let arr = [1, 2, 3]
arr[1] = 20
arr
"""
        assert run(code) == [1, 20, 3]

    def test_nested_array(self):
        assert run("[[1, 2], [3, 4]][0][1]") == 2

    def test_array_methods(self):
        assert run("[3, 1, 2].sort()") == [1, 2, 3]
        assert run("[1, 2, 3].reverse()") == [3, 2, 1]
        assert run("[1, 2, 3].length") == 3
        assert run("[1, 2, 3].contains(2)") is True
        assert run("[1, 2, 3].first") == 1
        assert run("[1, 2, 3].last") == 3


class TestDicts:
    def test_create(self):
        result = run('{"a": 1, "b": 2}')
        assert result == {"a": 1, "b": 2}

    def test_access(self):
        assert run('{"name": "Haji"}["name"]') == "Haji"

    def test_key_not_found(self):
        with pytest.raises(TLIndex):
            run('{"a": 1}["b"]')

    def test_set_key(self):
        code = """
let d = {"a": 1}
d["b"] = 2
d
"""
        assert run(code) == {"a": 1, "b": 2}

    def test_keys_values(self):
        code = 'keys({"a": 1, "b": 2})'
        result = run(code)
        assert sorted(result) == ["a", "b"]

    def test_has(self):
        assert run('has({"a": 1}, "a")') is True
        assert run('has({"a": 1}, "b")') is False

    def test_dot_access(self):
        code = """
let obj = {"name": "Haji", "age": 25}
obj.name
"""
        assert run(code) == "Haji"

    def test_dict_methods(self):
        assert run('{"a": 1, "b": 2}.length') == 2
        assert run('{"a": 1}.has("a")') is True


class TestBuiltins:
    def test_len_string(self):
        assert run('len("hello")') == 5

    def test_len_array(self):
        assert run("len([1, 2, 3])") == 3

    def test_type(self):
        assert run("type(42)") == "int"
        assert run("type(3.14)") == "float"
        assert run('type("hello")') == "string"
        assert run("type(true)") == "bool"
        assert run("type(null)") == "null"
        assert run("type([])") == "array"
        assert run("type({})") == "dict"

    def test_str_conversion(self):
        assert run("str(42)") == "42"
        assert run("str(true)") == "true"

    def test_int_conversion(self):
        assert run('int("42")') == 42
        assert run("int(3.7)") == 3

    def test_float_conversion(self):
        assert run('float("3.14")') == pytest.approx(3.14)

    def test_range(self):
        assert run("range(5)") == [0, 1, 2, 3, 4]
        assert run("range(2, 5)") == [2, 3, 4]
        assert run("range(0, 10, 2)") == [0, 2, 4, 6, 8]

    def test_abs(self):
        assert run("abs(-5)") == 5
        assert run("abs(5)") == 5

    def test_min_max(self):
        assert run("min(1, 2, 3)") == 1
        assert run("max(1, 2, 3)") == 3
        assert run("min([5, 3, 8])") == 3

    def test_sum(self):
        assert run("sum([1, 2, 3, 4, 5])") == 15

    def test_sorted(self):
        assert run("sorted([3, 1, 2])") == [1, 2, 3]

    def test_reversed(self):
        assert run("reversed([1, 2, 3])") == [3, 2, 1]
        assert run('reversed("abc")') == "cba"

    def test_join(self):
        assert run('join(["a", "b", "c"], ", ")') == "a, b, c"

    def test_split(self):
        assert run('split("a,b,c", ",")') == ["a", "b", "c"]

    def test_replace(self):
        assert run('replace("hello world", "world", "TinyLang")') == "hello TinyLang"

    def test_upper_lower(self):
        assert run('upper("hello")') == "HELLO"
        assert run('lower("HELLO")') == "hello"

    def test_contains(self):
        assert run('contains("hello", "ell")') is True
        assert run("contains([1, 2, 3], 2)") is True

    def test_format(self):
        assert run('format("Hello, {}!", "World")') == "Hello, World!"

    def test_map(self):
        code = "map((x) => x * 2, [1, 2, 3])"
        assert run(code) == [2, 4, 6]

    def test_filter(self):
        code = "filter((x) => x > 2, [1, 2, 3, 4])"
        assert run(code) == [3, 4]

    def test_reduce(self):
        code = "reduce((a, b) => a + b, [1, 2, 3, 4], 0)"
        assert run(code) == 10

    def test_enumerate(self):
        code = "enumerate([10, 20, 30])"
        assert run(code) == [[0, 10], [1, 20], [2, 30]]

    def test_zip(self):
        code = "zip([1, 2], [3, 4])"
        assert run(code) == [[1, 3], [2, 4]]

    def test_math_functions(self):
        assert run("floor(3.7)") == 3
        assert run("ceil(3.2)") == 4
        assert run("round(3.456, 1)") == 3.5
        assert run("sqrt(16)") == 4.0

    def test_constants(self):
        assert run("PI") == pytest.approx(3.14159, rel=1e-4)
        assert run("E") == pytest.approx(2.71828, rel=1e-4)

    def test_char_ord(self):
        assert run('char(65)') == "A"
        assert run('ord("A")') == 65

    def test_slice(self):
        assert run("slice([1, 2, 3, 4], 1, 3)") == [2, 3]
        assert run('slice("hello", 0, 3)') == "hel"


class TestPipeline:
    def test_simple_pipe(self):
        code = "[1, 2, 3] |> sum"
        assert run(code) == 6

    def test_pipe_to_user_function(self):
        code = """
fn double_sum(arr) {
    return sum(arr) * 2
}
[1, 2, 3] |> double_sum
"""
        assert run(code) == 12


class TestErrorHandling:
    def test_try_catch(self):
        code = """
let result = null
try {
    throw "error!"
} catch e {
    result = e
}
result
"""
        assert run(code) == "error!"

    def test_try_catch_runtime(self):
        code = """
let result = null
try {
    let x = 1 / 0
} catch e {
    result = e
}
result
"""
        assert run(code) == "Division by zero"

    def test_throw_structured(self):
        code = """
let result = null
try {
    throw {"code": 404, "msg": "Not found"}
} catch e {
    result = e["code"]
}
result
"""
        assert run(code) == 404

    def test_nested_try(self):
        code = """
let result = null
try {
    try {
        throw "inner"
    } catch e {
        throw "outer: " + e
    }
} catch e {
    result = e
}
result
"""
        assert run(code) == "outer: inner"


class TestScoping:
    def test_block_scope(self):
        code = """
let x = 1
if true {
    let y = 2
    x = x + y
}
x
"""
        assert run(code) == 3

    def test_closure_captures(self):
        code = """
fn make_adder(n) {
    return (x) => x + n
}
let add5 = make_adder(5)
add5(10)
"""
        assert run(code) == 15

    def test_nested_closures(self):
        code = """
fn outer() {
    let x = 10
    fn middle() {
        let y = 20
        fn inner() {
            return x + y
        }
        return inner
    }
    return middle
}
outer()()()
"""
        assert run(code) == 30


class TestStringMethods:
    def test_starts_with(self):
        assert run('starts_with("hello", "hel")') is True
        assert run('starts_with("hello", "xyz")') is False

    def test_ends_with(self):
        assert run('ends_with("hello", "llo")') is True

    def test_string_index(self):
        assert run('"hello"[0]') == "h"
        assert run('"hello"[-1]') == "o"

    def test_string_dot_methods(self):
        assert run('"hello".length') == 5
        assert run('"hello".upper()') == "HELLO"
        assert run('"HELLO".lower()') == "hello"
        assert run('"hello world".contains("world")') is True
        assert run('"hello world".find("world")') == 6
        assert run('"hello world".starts_with("hello")') is True


class TestEdgeCases:
    def test_empty_program(self):
        assert run("") is None

    def test_truthy_values(self):
        assert run("bool(1)") is True
        assert run("bool(0)") is False
        assert run('bool("")') is False
        assert run('bool("a")') is True
        assert run("bool([])") is False
        assert run("bool([1])") is True
        assert run("bool(null)") is False

    def test_nested_arrays(self):
        code = """
let matrix = [[1, 2], [3, 4]]
matrix[0][1] + matrix[1][0]
"""
        assert run(code) == 5

    def test_string_in_array(self):
        code = """
let words = ["hello", "world"]
join(words, " ")
"""
        assert run(code) == "hello world"

    def test_multiple_returns(self):
        code = """
fn test(x) {
    if x > 0 { return "positive" }
    if x < 0 { return "negative" }
    return "zero"
}
test(0)
"""
        assert run(code) == "zero"
