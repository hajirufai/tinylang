"""Interactive REPL for TinyLang.

Provides a Read-Eval-Print Loop with multi-line input detection,
colored output, and command history.
"""

import sys

from .lexer import Lexer
from .parser import Parser
from .interpreter import Interpreter
from .builtins import stringify
from .errors import TinyLangError


# ANSI color codes
CYAN = "\033[36m"
GREEN = "\033[32m"
RED = "\033[31m"
YELLOW = "\033[33m"
DIM = "\033[2m"
RESET = "\033[0m"
BOLD = "\033[1m"


def needs_continuation(source: str) -> bool:
    """Check if the source needs more lines (unclosed braces/parens)."""
    depth_brace = 0
    depth_paren = 0
    depth_bracket = 0
    in_string = False
    string_char = None
    escape = False

    for ch in source:
        if escape:
            escape = False
            continue
        if ch == "\\":
            if in_string:
                escape = True
            continue
        if in_string:
            if ch == string_char:
                in_string = False
            continue
        if ch in ('"', "'"):
            in_string = True
            string_char = ch
            continue
        if ch == "{":
            depth_brace += 1
        elif ch == "}":
            depth_brace -= 1
        elif ch == "(":
            depth_paren += 1
        elif ch == ")":
            depth_paren -= 1
        elif ch == "[":
            depth_bracket += 1
        elif ch == "]":
            depth_bracket -= 1

    return depth_brace > 0 or depth_paren > 0 or depth_bracket > 0


def run_repl():
    """Start the TinyLang interactive REPL."""
    interp = Interpreter("<repl>")

    print(f"{BOLD}{CYAN}TinyLang{RESET} {DIM}v1.0.0{RESET}")
    print(f"{DIM}Type 'help' for help, 'exit' to quit{RESET}")
    print()

    while True:
        try:
            source = input(f"{GREEN}tl>{RESET} ")
        except (EOFError, KeyboardInterrupt):
            print(f"\n{DIM}Goodbye!{RESET}")
            break

        source = source.strip()
        if not source:
            continue

        # Commands
        if source == "exit" or source == "quit":
            print(f"{DIM}Goodbye!{RESET}")
            break

        if source == "help":
            print_help()
            continue

        if source == "clear":
            print("\033[2J\033[H", end="")
            continue

        if source == "env":
            print_env(interp)
            continue

        # Multi-line input
        while needs_continuation(source):
            try:
                continuation = input(f"{GREEN}..>{RESET} ")
            except (EOFError, KeyboardInterrupt):
                print()
                source = ""
                break
            source += "\n" + continuation

        if not source.strip():
            continue

        # Execute
        try:
            lexer = Lexer(source, "<repl>")
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            program = parser.parse()
            result = interp.run(program)

            if result is not None:
                print(f"{CYAN}=> {stringify(result)}{RESET}")
        except TinyLangError as e:
            print(f"{RED}{e.format()}{RESET}")
        except Exception as e:
            print(f"{RED}Internal error: {e}{RESET}")


def print_help():
    """Print REPL help information."""
    print(f"""
{BOLD}TinyLang REPL Commands:{RESET}
  {YELLOW}help{RESET}    Show this help
  {YELLOW}exit{RESET}    Exit the REPL
  {YELLOW}clear{RESET}   Clear the screen
  {YELLOW}env{RESET}     Show defined variables

{BOLD}Language Quick Reference:{RESET}
  {DIM}// Variables{RESET}
  let x = 42
  const PI = 3.14

  {DIM}// Functions{RESET}
  fn add(a, b) {{ return a + b }}

  {DIM}// Arrow functions{RESET}
  let double = (x) => x * 2

  {DIM}// Control flow{RESET}
  if x > 0 {{ print("positive") }}
  for i in range(10) {{ print(i) }}
  while x > 0 {{ x -= 1 }}

  {DIM}// Collections{RESET}
  let arr = [1, 2, 3]
  let dict = {{"key": "value"}}

  {DIM}// Pipeline{RESET}
  [1, 2, 3] |> sum |> print

  {DIM}// Error handling{RESET}
  try {{ throw "oops" }} catch e {{ print(e) }}
""")


def print_env(interp: Interpreter):
    """Print user-defined variables in the environment."""
    from .builtins import get_builtins, repr_value
    builtin_names = set(get_builtins().keys()) | {"PI", "E", "INF", "NAN"}
    user_vars = {
        k: v for k, v in interp.global_env.variables.items()
        if k not in builtin_names
    }
    if not user_vars:
        print(f"{DIM}No user-defined variables{RESET}")
        return
    for name, value in user_vars.items():
        const_marker = f" {DIM}(const){RESET}" if name in interp.global_env.constants else ""
        print(f"  {YELLOW}{name}{RESET} = {repr_value(value)}{const_marker}")
