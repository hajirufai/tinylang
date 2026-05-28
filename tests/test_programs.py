"""Integration tests — run full TinyLang programs."""

import pytest
import sys
import os
import io
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from tinylang.lexer import Lexer
from tinylang.parser import Parser
from tinylang.interpreter import Interpreter


def run_program(source: str) -> str:
    """Run a TinyLang program and capture stdout."""
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    program = parser.parse()
    interp = Interpreter()

    f = io.StringIO()
    with redirect_stdout(f):
        interp.run(program)
    return f.getvalue()


class TestFibonacci:
    def test_recursive(self):
        code = """
fn fib(n) {
    if n <= 1 { return n }
    return fib(n - 1) + fib(n - 2)
}
print(fib(10))
"""
        output = run_program(code)
        assert output.strip() == "55"

    def test_iterative(self):
        code = """
fn fib(n) {
    if n <= 1 { return n }
    let a = 0
    let b = 1
    for i in range(2, n + 1) {
        let temp = b
        b = a + b
        a = temp
    }
    return b
}
print(fib(20))
"""
        output = run_program(code)
        assert output.strip() == "6765"


class TestFizzBuzz:
    def test_fizzbuzz(self):
        code = """
let results = []
for i in range(1, 16) {
    if i % 15 == 0 {
        push(results, "FizzBuzz")
    } else if i % 3 == 0 {
        push(results, "Fizz")
    } else if i % 5 == 0 {
        push(results, "Buzz")
    } else {
        push(results, str(i))
    }
}
print(join(results, " "))
"""
        output = run_program(code)
        assert output.strip() == "1 2 Fizz 4 Buzz Fizz 7 8 Fizz Buzz 11 Fizz 13 14 FizzBuzz"


class TestSorting:
    def test_bubble_sort(self):
        code = """
fn bubble_sort(arr) {
    let n = len(arr)
    let result = slice(arr, 0)
    for i in range(n) {
        for j in range(0, n - i - 1) {
            if result[j] > result[j + 1] {
                let temp = result[j]
                result[j] = result[j + 1]
                result[j + 1] = temp
            }
        }
    }
    return result
}
let sorted_arr = bubble_sort([64, 34, 25, 12, 22, 11, 90])
print(sorted_arr)
"""
        output = run_program(code)
        assert output.strip() == "[11, 12, 22, 25, 34, 64, 90]"


class TestBinarySearch:
    def test_found(self):
        code = """
fn binary_search(arr, target) {
    let low = 0
    let high = len(arr) - 1
    while low <= high {
        let mid = floor((low + high) / 2)
        if arr[mid] == target { return mid }
        else if arr[mid] < target { low = mid + 1 }
        else { high = mid - 1 }
    }
    return -1
}
print(binary_search([2, 5, 8, 12, 16, 23, 38], 23))
"""
        output = run_program(code)
        assert output.strip() == "5"

    def test_not_found(self):
        code = """
fn binary_search(arr, target) {
    let low = 0
    let high = len(arr) - 1
    while low <= high {
        let mid = floor((low + high) / 2)
        if arr[mid] == target { return mid }
        else if arr[mid] < target { low = mid + 1 }
        else { high = mid - 1 }
    }
    return -1
}
print(binary_search([2, 5, 8, 12], 99))
"""
        output = run_program(code)
        assert output.strip() == "-1"


class TestClosures:
    def test_counter(self):
        code = """
fn make_counter(start) {
    let count = start
    fn inc() {
        count = count + 1
        return count
    }
    return inc
}
let c = make_counter(0)
print(c())
print(c())
print(c())
"""
        output = run_program(code)
        lines = output.strip().split("\n")
        assert lines == ["1", "2", "3"]

    def test_independent_counters(self):
        code = """
fn make_counter() {
    let count = 0
    fn inc() {
        count = count + 1
        return count
    }
    return inc
}
let c1 = make_counter()
let c2 = make_counter()
c1()
c1()
c1()
c2()
print(c1())
print(c2())
"""
        output = run_program(code)
        lines = output.strip().split("\n")
        assert lines == ["4", "2"]


class TestDataStructures:
    def test_stack(self):
        code = """
fn make_stack() {
    let items = []
    fn push_item(val) { push(items, val) }
    fn pop_item() { return pop(items) }
    fn peek_item() { return items[len(items) - 1] }
    fn size() { return len(items) }
    return {"push": push_item, "pop": pop_item, "peek": peek_item, "size": size}
}
let s = make_stack()
s["push"](10)
s["push"](20)
s["push"](30)
print(s["peek"]())
print(s["pop"]())
print(s["size"]())
"""
        output = run_program(code)
        lines = output.strip().split("\n")
        assert lines == ["30", "30", "2"]


class TestFunctionalPatterns:
    def test_map_filter_reduce(self):
        code = """
let nums = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
let result = reduce(
    (a, b) => a + b,
    filter((x) => x % 2 == 0, map((x) => x * x, nums)),
    0
)
print(result)
"""
        output = run_program(code)
        # Even squares: 4 + 16 + 36 + 64 + 100 = 220
        assert output.strip() == "220"

    def test_memoize(self):
        code = """
fn memoize(func) {
    let cache = {}
    fn memoized(n) {
        let key = str(n)
        if has(cache, key) { return cache[key] }
        let result = func(n)
        cache[key] = result
        return result
    }
    return memoized
}

fn slow_fib(n) {
    if n <= 1 { return n }
    return fast_fib(n - 1) + fast_fib(n - 2)
}
let fast_fib = memoize(slow_fib)
print(fast_fib(20))
"""
        output = run_program(code)
        assert output.strip() == "6765"


class TestErrorHandling:
    def test_try_catch_flow(self):
        code = """
fn safe_divide(a, b) {
    try {
        if b == 0 { throw "cannot divide by zero" }
        return a / b
    } catch e {
        return format("Error: {}", e)
    }
}
print(safe_divide(10, 2))
print(safe_divide(10, 0))
"""
        output = run_program(code)
        lines = output.strip().split("\n")
        assert lines[0] == "5"
        assert lines[1] == "Error: cannot divide by zero"


class TestCaesarCipher:
    def test_encrypt_decrypt(self):
        code = """
fn caesar(text, shift) {
    let result = []
    for ch in split(text, "") {
        let code = ord(ch)
        if code >= 65 and code <= 90 {
            push(result, char(((code - 65 + shift) % 26) + 65))
        } else if code >= 97 and code <= 122 {
            push(result, char(((code - 97 + shift) % 26) + 97))
        } else {
            push(result, ch)
        }
    }
    return join(result, "")
}
let msg = "Hello"
let enc = caesar(msg, 13)
let dec = caesar(enc, 13)
print(enc)
print(dec)
"""
        output = run_program(code)
        lines = output.strip().split("\n")
        assert lines[0] == "Uryyb"
        assert lines[1] == "Hello"


class TestComplexPrograms:
    def test_word_counter(self):
        code = """
fn word_count(text) {
    let words = split(lower(text), " ")
    let counts = {}
    for word in words {
        let w = strip(word)
        if len(w) > 0 {
            if has(counts, w) {
                counts[w] = counts[w] + 1
            } else {
                counts[w] = 1
            }
        }
    }
    return counts
}
let freq = word_count("the cat sat on the mat the cat")
print(freq["the"])
print(freq["cat"])
print(freq["sat"])
"""
        output = run_program(code)
        lines = output.strip().split("\n")
        assert lines == ["3", "2", "1"]

    def test_matrix_transpose(self):
        code = """
fn transpose(m) {
    let rows = len(m)
    let cols = len(m[0])
    let result = []
    for j in range(cols) {
        let row = []
        for i in range(rows) {
            push(row, m[i][j])
        }
        push(result, row)
    }
    return result
}
let m = [[1, 2, 3], [4, 5, 6]]
let t = transpose(m)
print(t[0])
print(t[1])
print(t[2])
"""
        output = run_program(code)
        lines = output.strip().split("\n")
        assert lines == ["[1, 4]", "[2, 5]", "[3, 6]"]
