"""Command-line interface for TinyLang.

Provides commands to run files, start the REPL, tokenize, and parse
TinyLang source code. Uses rich formatting when available.
"""

import argparse
import sys
import os
import json

from .lexer import Lexer
from .parser import Parser
from .interpreter import Interpreter
from .repl import run_repl
from .builtins import stringify
from .errors import TinyLangError


def run_file(filepath: str, show_ast: bool = False, show_tokens: bool = False):
    """Execute a TinyLang file."""
    if not os.path.exists(filepath):
        print(f"Error: File not found: {filepath}", file=sys.stderr)
        sys.exit(1)

    with open(filepath, "r") as f:
        source = f.read()

    try:
        # Tokenize
        lexer = Lexer(source, filepath)
        tokens = lexer.tokenize()

        if show_tokens:
            print("=== Tokens ===")
            for token in tokens:
                if token.type.name != "NEWLINE":
                    print(f"  {token}")
            print()

        # Parse
        parser = Parser(tokens)
        program = parser.parse()

        if show_ast:
            print("=== AST ===")
            print_ast(program)
            print()

        # Execute
        interp = Interpreter(filepath)
        interp.run(program)

    except TinyLangError as e:
        print(f"{filepath}: {e.format()}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nInterrupted", file=sys.stderr)
        sys.exit(130)


def run_string(code: str):
    """Execute a TinyLang code string."""
    try:
        lexer = Lexer(code, "<string>")
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        program = parser.parse()
        interp = Interpreter("<string>")
        result = interp.run(program)
        if result is not None:
            print(stringify(result))
    except TinyLangError as e:
        print(f"{e.format()}", file=sys.stderr)
        sys.exit(1)


def tokenize_file(filepath: str):
    """Tokenize a file and print tokens."""
    if not os.path.exists(filepath):
        print(f"Error: File not found: {filepath}", file=sys.stderr)
        sys.exit(1)

    with open(filepath, "r") as f:
        source = f.read()

    try:
        lexer = Lexer(source, filepath)
        tokens = lexer.tokenize()
        for token in tokens:
            if token.type.name not in ("NEWLINE", "EOF"):
                print(f"L{token.line:3d}:{token.column:<3d}  {token.type.name:<16s}  {token.value!r}")
    except TinyLangError as e:
        print(f"{e.format()}", file=sys.stderr)
        sys.exit(1)


def print_ast(node, indent=0):
    """Pretty-print an AST node."""
    prefix = "  " * indent
    name = type(node).__name__
    skip_fields = {"line", "column"}

    fields = {}
    for key, value in vars(node).items():
        if key in skip_fields:
            continue
        fields[key] = value

    if not fields:
        print(f"{prefix}{name}")
        return

    # Check if all fields are simple
    simple = all(
        isinstance(v, (int, float, str, bool, type(None)))
        for v in fields.values()
    )

    if simple:
        field_str = ", ".join(f"{k}={v!r}" for k, v in fields.items())
        print(f"{prefix}{name}({field_str})")
    else:
        print(f"{prefix}{name}:")
        for key, value in fields.items():
            if isinstance(value, list):
                print(f"{prefix}  {key}:")
                for item in value:
                    if hasattr(item, "__dataclass_fields__"):
                        print_ast(item, indent + 2)
                    elif isinstance(item, tuple):
                        print(f"{prefix}    pair:")
                        for sub in item:
                            if hasattr(sub, "__dataclass_fields__"):
                                print_ast(sub, indent + 3)
                            else:
                                print(f"{prefix}      {sub!r}")
                    else:
                        print(f"{prefix}    {item!r}")
            elif hasattr(value, "__dataclass_fields__"):
                print(f"{prefix}  {key}:")
                print_ast(value, indent + 2)
            else:
                print(f"{prefix}  {key}: {value!r}")


def main():
    """Entry point for the TinyLang CLI."""
    parser = argparse.ArgumentParser(
        prog="tinylang",
        description="TinyLang — A complete programming language interpreter",
    )
    parser.add_argument(
        "file", nargs="?",
        help="TinyLang source file to execute (.tl)",
    )
    parser.add_argument(
        "-e", "--eval",
        help="Evaluate a code string",
    )
    parser.add_argument(
        "--tokens", action="store_true",
        help="Show tokens before execution",
    )
    parser.add_argument(
        "--ast", action="store_true",
        help="Show AST before execution",
    )
    parser.add_argument(
        "--tokenize", metavar="FILE",
        help="Tokenize a file and print tokens",
    )
    parser.add_argument(
        "--version", action="version",
        version="TinyLang 1.0.0",
    )

    args = parser.parse_args()

    if args.tokenize:
        tokenize_file(args.tokenize)
    elif args.eval:
        run_string(args.eval)
    elif args.file:
        run_file(args.file, show_ast=args.ast, show_tokens=args.tokens)
    else:
        run_repl()


if __name__ == "__main__":
    main()
