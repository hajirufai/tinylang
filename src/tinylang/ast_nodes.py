"""AST node definitions for TinyLang.

Every syntactic construct is represented as a dataclass node.
The interpreter walks these nodes to execute programs.
"""

from dataclasses import dataclass, field
from typing import Any


# --- Base ---

@dataclass
class Node:
    """Base AST node."""
    line: int = 0
    column: int = 0


# --- Program ---

@dataclass
class Program(Node):
    """Root node containing a list of statements."""
    statements: list[Node] = field(default_factory=list)


# --- Literals ---

@dataclass
class IntegerLiteral(Node):
    value: int = 0


@dataclass
class FloatLiteral(Node):
    value: float = 0.0


@dataclass
class StringLiteral(Node):
    value: str = ""


@dataclass
class BooleanLiteral(Node):
    value: bool = False


@dataclass
class NullLiteral(Node):
    pass


@dataclass
class ArrayLiteral(Node):
    elements: list[Node] = field(default_factory=list)


@dataclass
class DictLiteral(Node):
    pairs: list[tuple[Node, Node]] = field(default_factory=list)


# --- Expressions ---

@dataclass
class Identifier(Node):
    name: str = ""


@dataclass
class BinaryOp(Node):
    left: Node = None
    op: str = ""
    right: Node = None


@dataclass
class UnaryOp(Node):
    op: str = ""
    operand: Node = None


@dataclass
class LogicalOp(Node):
    left: Node = None
    op: str = ""  # "and" or "or"
    right: Node = None


@dataclass
class ComparisonOp(Node):
    left: Node = None
    op: str = ""
    right: Node = None


@dataclass
class Assignment(Node):
    target: Node = None
    value: Node = None


@dataclass
class CompoundAssignment(Node):
    target: Node = None
    op: str = ""  # +=, -=, *=, /=
    value: Node = None


@dataclass
class CallExpression(Node):
    callee: Node = None
    arguments: list[Node] = field(default_factory=list)


@dataclass
class IndexExpression(Node):
    obj: Node = None
    index: Node = None


@dataclass
class DotExpression(Node):
    obj: Node = None
    attribute: str = ""


@dataclass
class PipeExpression(Node):
    """Pipeline operator: value |> function."""
    value: Node = None
    function: Node = None


@dataclass
class ArrowFunction(Node):
    """Lambda expression: (params) => expression."""
    params: list[str] = field(default_factory=list)
    body: Node = None


@dataclass
class TernaryExpression(Node):
    """Ternary: condition ? then_expr : else_expr (we use if/else inline)."""
    condition: Node = None
    then_expr: Node = None
    else_expr: Node = None


# --- Statements ---

@dataclass
class LetDeclaration(Node):
    name: str = ""
    value: Node = None
    is_const: bool = False


@dataclass
class FunctionDeclaration(Node):
    name: str = ""
    params: list[str] = field(default_factory=list)
    body: list[Node] = field(default_factory=list)
    defaults: list[Node | None] = field(default_factory=list)


@dataclass
class ReturnStatement(Node):
    value: Node = None


@dataclass
class IfStatement(Node):
    condition: Node = None
    then_body: list[Node] = field(default_factory=list)
    else_body: list[Node] = field(default_factory=list)


@dataclass
class WhileStatement(Node):
    condition: Node = None
    body: list[Node] = field(default_factory=list)


@dataclass
class ForStatement(Node):
    variable: str = ""
    iterable: Node = None
    body: list[Node] = field(default_factory=list)


@dataclass
class BreakStatement(Node):
    pass


@dataclass
class ContinueStatement(Node):
    pass


@dataclass
class TryCatchStatement(Node):
    try_body: list[Node] = field(default_factory=list)
    catch_var: str = ""
    catch_body: list[Node] = field(default_factory=list)


@dataclass
class ThrowStatement(Node):
    value: Node = None


@dataclass
class ImportStatement(Node):
    module: str = ""
    alias: str = ""


@dataclass
class ExpressionStatement(Node):
    expression: Node = None


@dataclass
class IndexAssignment(Node):
    obj: Node = None
    index: Node = None
    value: Node = None
