"""TinyLang — A complete programming language interpreter built from scratch.

Includes a lexer, recursive-descent parser, AST, tree-walking interpreter,
closures, first-class functions, collections, error handling, and REPL.
"""

__version__ = "1.0.0"

from .lexer import Lexer
from .parser import Parser
from .interpreter import Interpreter
from .environment import Environment
from .errors import TinyLangError

__all__ = [
    "Lexer",
    "Parser",
    "Interpreter",
    "Environment",
    "TinyLangError",
]
