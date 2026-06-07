# TinyLang 🔤

[![CI](https://github.com/hajirufai/tinylang/actions/workflows/ci.yml/badge.svg)](https://github.com/hajirufai/tinylang/actions)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

**A complete programming language interpreter built from scratch in Python** — lexer, recursive-descent parser, AST, tree-walking interpreter, closures, first-class functions, error handling, pipeline operator, and an interactive REPL.

🌐 **[Live Demo & Docs](https://hajirufai.github.io/tinylang/)**

---

## ✨ Features

| Category | Features |
|----------|----------|
| **Types** | Integers, floats, strings, booleans, null, arrays, dictionaries |
| **Functions** | First-class, closures, arrow functions, default parameters, recursion |
| **Control Flow** | if/else if/else, while, for-in, break, continue |
| **Operators** | Arithmetic, comparison, logical, string, assignment, compound, power, pipeline (`\|>`) |
| **Error Handling** | try/catch/throw with structured errors |
| **Collections** | Arrays (push/pop/sort/filter/map), dicts (keys/values/has) |
| **Builtins** | 60+ functions: I/O, math, string, type, functional, utility |
| **Modules** | Import system with `import "module" as alias` |
| **REPL** | Interactive mode with multi-line input, colored output, history |
| **Methods** | Dot-access methods on strings, arrays, and dicts |

## 🚀 Quick Start

```bash
# Install from source
git clone https://github.com/hajirufai/tinylang.git
cd tinylang
pip install -e .

# Run a program
tinylang examples/hello.tl

# Start the REPL
tinylang

# Evaluate an expression
tinylang -e 'print("Hello, TinyLang!")'
```

### Docker

```bash
docker build -t tinylang .
docker run -it tinylang            # REPL
docker run tinylang examples/hello.tl  # Run file
```

## 📖 Language Tour

### Variables & Constants

```javascript
let name = "Haji"
let age = 25
const PI = 3.14159

name = "Rufai"   // OK — mutable
// PI = 3.0      // ERROR — constant
```

### Functions & Closures

```javascript
// Named function with default parameter
fn greet(name, greeting = "Hello") {
    return format("{}, {}!", greeting, name)
}
print(greet("World"))  // Hello, World!

// Arrow function
let double = (x) => x * 2

// Closures
fn make_counter() {
    let count = 0
    return fn() {
        count = count + 1
        return count
    }
}
let counter = make_counter()
print(counter())  // 1
print(counter())  // 2
```

### Collections

```javascript
// Arrays
let fruits = ["apple", "banana", "cherry"]
push(fruits, "date")
let first = fruits[0]        // "apple"
let last = fruits[-1]        // "date"

// Dictionaries
let user = {
    "name": "Haji",
    "skills": ["Python", "SQL"],
    "active": true,
}
print(user.name)             // "Haji"
user["role"] = "Engineer"    // Add key
```

### Control Flow

```javascript
// Conditionals
if age >= 18 {
    print("Adult")
} else if age >= 13 {
    print("Teen")
} else {
    print("Child")
}

// For loop
for item in ["a", "b", "c"] {
    print(item)
}

// While loop with break
let i = 0
while true {
    if i >= 5 { break }
    i += 1
}
```

### Functional Programming

```javascript
let numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

// Map, filter, reduce
let evens = filter((n) => n % 2 == 0, numbers)
let doubled = map((n) => n * 2, evens)
let total = reduce((a, b) => a + b, doubled, 0)
print(total)  // 60

// Pipeline operator
let result = numbers
    |> sum
    |> str
print(result)  // "55"
```

### Error Handling

```javascript
fn safe_divide(a, b) {
    try {
        if b == 0 {
            throw {"code": "DIV_ZERO", "msg": "Cannot divide by zero"}
        }
        return a / b
    } catch err {
        print(format("Error: {}", err["msg"]))
        return null
    }
}

safe_divide(10, 0)  // Error: Cannot divide by zero
```

### String Methods

```javascript
let s = "Hello, World!"
print(s.length)              // 13
print(s.upper())             // "HELLO, WORLD!"
print(s.lower())             // "hello, world!"
print(s.contains("World"))   // true
print(s.starts_with("He"))   // true
print(s.find("World"))       // 7
```

## 🏗️ Architecture

```
Source Code → Lexer → Tokens → Parser → AST → Interpreter → Result
                                  ↓
                            Environment
                          (scope chain)
```

### Compiler Pipeline

| Phase | Module | Description |
|-------|--------|-------------|
| **Lexer** | `lexer.py` | Single-pass tokenizer — strings, numbers, operators, keywords |
| **Parser** | `parser.py` | Recursive-descent with operator precedence climbing |
| **AST** | `ast_nodes.py` | 30+ dataclass-based node types |
| **Interpreter** | `interpreter.py` | Tree-walking evaluator with visitor pattern |
| **Environment** | `environment.py` | Lexical scoping with closure capture |
| **Builtins** | `builtins.py` | 60+ built-in functions and constants |
| **REPL** | `repl.py` | Interactive mode with multi-line detection |
| **CLI** | `cli.py` | Command-line interface with file/eval/token/ast modes |

### Project Structure

```
tinylang/
├── src/tinylang/
│   ├── tokens.py          # Token types and keywords
│   ├── lexer.py           # Tokenizer
│   ├── ast_nodes.py       # AST node definitions
│   ├── parser.py          # Recursive-descent parser
│   ├── environment.py     # Lexical scoping
│   ├── builtins.py        # Built-in functions
│   ├── interpreter.py     # Tree-walking interpreter
│   ├── errors.py          # Error hierarchy
│   ├── repl.py            # Interactive REPL
│   └── cli.py             # CLI entry point
├── stdlib/                # Standard library modules
│   ├── math.tl            # Math utilities
│   └── string.tl          # String utilities
├── examples/              # Example programs
│   ├── hello.tl           # Hello world
│   ├── fibonacci.tl       # Fibonacci sequences
│   ├── closures.tl        # Closures & higher-order functions
│   ├── data_structures.tl # Stack, linked list, binary search, sort
│   ├── error_handling.tl  # Try/catch patterns
│   ├── functional.tl      # Functional programming patterns
│   └── advent.tl          # Algorithm challenges
├── tests/                 # 248 tests
│   ├── test_lexer.py      # Lexer tests
│   ├── test_parser.py     # Parser tests
│   ├── test_interpreter.py# Interpreter tests
│   └── test_programs.py   # Integration tests
├── docs/                  # Documentation
├── .github/workflows/     # CI/CD
├── Dockerfile             # Container support
└── pyproject.toml         # Project config
```

## 🧪 Testing

```bash
# Run all 248 tests
pytest -v

# Run specific test module
pytest tests/test_lexer.py -v
pytest tests/test_interpreter.py -v

# Run a specific test
pytest tests/test_programs.py::TestCaesarCipher -v
```

## 📚 Built-in Functions

<details>
<summary><strong>I/O</strong></summary>

- `print(*args)` — Print values to stdout
- `input(prompt)` — Read user input

</details>

<details>
<summary><strong>Type Conversion</strong></summary>

- `int(x)`, `float(x)`, `str(x)`, `bool(x)` — Convert types
- `type(x)` — Get type name as string

</details>

<details>
<summary><strong>Collections</strong></summary>

- `len(x)` — Length of string, array, or dict
- `push(arr, val)` — Append to array
- `pop(arr)` — Remove and return last element
- `keys(dict)`, `values(dict)` — Dict keys/values
- `has(dict, key)` — Check key existence
- `contains(seq, val)` — Check membership
- `slice(x, start, end)` — Subsequence
- `sorted(arr)` — Return sorted copy
- `reversed(x)` — Return reversed copy
- `enumerate(arr)` — Index-value pairs
- `zip(a, b)` — Pair elements

</details>

<details>
<summary><strong>Functional</strong></summary>

- `map(fn, arr)` — Transform each element
- `filter(fn, arr)` — Keep matching elements
- `reduce(fn, arr, init)` — Fold to single value

</details>

<details>
<summary><strong>String</strong></summary>

- `upper(s)`, `lower(s)`, `strip(s)` — Transform strings
- `split(s, sep)`, `join(arr, sep)` — Split/join
- `replace(s, old, new)` — String replacement
- `starts_with(s, prefix)`, `ends_with(s, suffix)` — Prefix/suffix check
- `find(s, sub)` — Find substring index
- `format(template, ...args)` — String formatting
- `char(code)`, `ord(ch)` — Character conversion

</details>

<details>
<summary><strong>Math</strong></summary>

- `abs(x)`, `min(...)`, `max(...)`, `sum(arr)` — Basics
- `floor(x)`, `ceil(x)`, `round(x, n)` — Rounding
- `sqrt(x)`, `log(x)`, `sin(x)`, `cos(x)` — Math functions
- `PI`, `E`, `INF` — Constants
- `range(start, stop, step)` — Generate sequences

</details>

## 🎯 Design Decisions

1. **Recursive-descent parser** — Cleaner and more educational than parser generators
2. **Tree-walking interpreter** — Simple, debuggable, and easy to extend
3. **Lexical scoping** — Closures capture their defining environment
4. **Python-like syntax** — Familiar to most developers, with curly braces for blocks
5. **Pipeline operator** — Enables clean data transformation chains
6. **Structured errors** — throw/catch with any value type (strings, dicts, etc.)

## 📝 License

MIT — see [LICENSE](LICENSE)

## 👤 Author

**Haji Rufai** — [GitHub](https://github.com/hajirufai) · [dev.to](https://dev.to/hajirufai)
