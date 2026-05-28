"""Tree-walking interpreter for TinyLang.

Evaluates AST nodes by recursively walking the tree. Handles all
TinyLang constructs including closures, error handling, and the
pipeline operator.
"""

import os

from .ast_nodes import (
    Program, IntegerLiteral, FloatLiteral, StringLiteral,
    BooleanLiteral, NullLiteral, ArrayLiteral, DictLiteral,
    Identifier, BinaryOp, UnaryOp, LogicalOp, ComparisonOp,
    Assignment, CompoundAssignment, CallExpression, IndexExpression,
    DotExpression, PipeExpression, ArrowFunction,
    LetDeclaration, FunctionDeclaration, ReturnStatement,
    IfStatement, WhileStatement, ForStatement,
    BreakStatement, ContinueStatement,
    TryCatchStatement, ThrowStatement, ImportStatement,
    ExpressionStatement, IndexAssignment,
)
from .environment import Environment
from .builtins import (
    get_builtins, TinyLangCallable, UserFunction,
    is_truthy, stringify, type_name,
)
from .errors import (
    RuntimeError as TLRuntimeError, TypeError as TLTypeError,
    DivisionByZeroError, IndexError as TLIndexError,
    BreakSignal, ContinueSignal, ReturnSignal, ThrowSignal,
)


MAX_CALL_DEPTH = 500
MAX_LOOP_ITERATIONS = 1_000_000


class Interpreter:
    """Evaluates TinyLang AST nodes."""

    def __init__(self, filename: str = "<stdin>"):
        self.filename = filename
        self.global_env = Environment(name="global")
        self.call_depth = 0
        self.output: list[str] = []  # captured output for testing

        # Load builtins
        for name, func in get_builtins().items():
            self.global_env.define(name, func)

        # Constants
        self.global_env.define("PI", 3.141592653589793, is_const=True)
        self.global_env.define("E", 2.718281828459045, is_const=True)
        self.global_env.define("INF", float("inf"), is_const=True)
        self.global_env.define("NAN", float("nan"), is_const=True)

    def run(self, program: Program, env: Environment = None) -> object:
        """Execute a program and return the last expression value."""
        if env is None:
            env = self.global_env
        result = None
        for stmt in program.statements:
            result = self.execute(stmt, env)
        return result

    def execute(self, node, env: Environment) -> object:
        """Execute a single AST node."""
        method_name = f"visit_{type(node).__name__}"
        visitor = getattr(self, method_name, None)
        if visitor is None:
            raise TLRuntimeError(
                f"Unknown node type: {type(node).__name__}",
                getattr(node, "line", 0),
                getattr(node, "column", 0),
            )
        return visitor(node, env)

    # --- Literals ---

    def visit_IntegerLiteral(self, node: IntegerLiteral, env):
        return node.value

    def visit_FloatLiteral(self, node: FloatLiteral, env):
        return node.value

    def visit_StringLiteral(self, node: StringLiteral, env):
        return node.value

    def visit_BooleanLiteral(self, node: BooleanLiteral, env):
        return node.value

    def visit_NullLiteral(self, node: NullLiteral, env):
        return None

    def visit_ArrayLiteral(self, node: ArrayLiteral, env):
        return [self.execute(el, env) for el in node.elements]

    def visit_DictLiteral(self, node: DictLiteral, env):
        result = {}
        for key_node, val_node in node.pairs:
            key = self.execute(key_node, env)
            val = self.execute(val_node, env)
            result[key] = val
        return result

    # --- Expressions ---

    def visit_Identifier(self, node: Identifier, env):
        return env.get(node.name, node.line, node.column)

    def visit_BinaryOp(self, node: BinaryOp, env):
        left = self.execute(node.left, env)
        right = self.execute(node.right, env)
        op = node.op

        if op == "+":
            if isinstance(left, str) or isinstance(right, str):
                return stringify(left) + stringify(right)
            if isinstance(left, list) and isinstance(right, list):
                return left + right
            if isinstance(left, (int, float)) and isinstance(right, (int, float)):
                result = left + right
                if isinstance(left, int) and isinstance(right, int):
                    return result
                return float(result)
            raise TLTypeError(
                f"Cannot add {type_name(left)} and {type_name(right)}",
                node.line, node.column,
            )

        if op == "-":
            self._check_numbers(left, right, "-", node)
            result = left - right
            return result if isinstance(left, float) or isinstance(right, float) else result

        if op == "*":
            if isinstance(left, str) and isinstance(right, int):
                return left * right
            if isinstance(left, int) and isinstance(right, str):
                return right * left
            if isinstance(left, list) and isinstance(right, int):
                return left * right
            self._check_numbers(left, right, "*", node)
            return left * right

        if op == "/":
            self._check_numbers(left, right, "/", node)
            if right == 0:
                raise DivisionByZeroError("Division by zero", node.line, node.column)
            return left / right

        if op == "%":
            self._check_numbers(left, right, "%", node)
            if right == 0:
                raise DivisionByZeroError("Modulo by zero", node.line, node.column)
            return left % right

        if op == "**":
            self._check_numbers(left, right, "**", node)
            return left ** right

        raise TLRuntimeError(f"Unknown operator: {op}", node.line, node.column)

    def visit_UnaryOp(self, node: UnaryOp, env):
        operand = self.execute(node.operand, env)
        if node.op == "-":
            if not isinstance(operand, (int, float)):
                raise TLTypeError(
                    f"Cannot negate {type_name(operand)}",
                    node.line, node.column,
                )
            return -operand
        if node.op == "not":
            return not is_truthy(operand)
        raise TLRuntimeError(f"Unknown unary operator: {node.op}", node.line, node.column)

    def visit_LogicalOp(self, node: LogicalOp, env):
        left = self.execute(node.left, env)
        if node.op == "or":
            return left if is_truthy(left) else self.execute(node.right, env)
        if node.op == "and":
            return self.execute(node.right, env) if is_truthy(left) else left
        raise TLRuntimeError(f"Unknown logical operator: {node.op}")

    def visit_ComparisonOp(self, node: ComparisonOp, env):
        left = self.execute(node.left, env)
        right = self.execute(node.right, env)
        op = node.op

        if op == "==":
            return left == right
        if op == "!=":
            return left != right
        if op == "<":
            return left < right
        if op == ">":
            return left > right
        if op == "<=":
            return left <= right
        if op == ">=":
            return left >= right

        raise TLRuntimeError(f"Unknown comparison operator: {op}")

    def visit_Assignment(self, node: Assignment, env):
        value = self.execute(node.value, env)
        if isinstance(node.target, Identifier):
            env.set(node.target.name, value, node.line, node.column)
            return value
        raise TLRuntimeError("Invalid assignment target", node.line, node.column)

    def visit_CompoundAssignment(self, node: CompoundAssignment, env):
        current = env.get(node.target.name, node.line, node.column)
        rhs = self.execute(node.value, env)
        op = node.op
        if op == "+=":
            if isinstance(current, str):
                result = current + stringify(rhs)
            elif isinstance(current, list):
                result = current + (rhs if isinstance(rhs, list) else [rhs])
            else:
                result = current + rhs
        elif op == "-=":
            result = current - rhs
        elif op == "*=":
            result = current * rhs
        elif op == "/=":
            if rhs == 0:
                raise DivisionByZeroError("Division by zero", node.line, node.column)
            result = current / rhs
        else:
            raise TLRuntimeError(f"Unknown compound operator: {op}")
        env.set(node.target.name, result, node.line, node.column)
        return result

    def visit_IndexAssignment(self, node: IndexAssignment, env):
        obj = self.execute(node.obj, env)
        index = self.execute(node.index, env)
        value = self.execute(node.value, env)
        if isinstance(obj, list):
            if not isinstance(index, int):
                raise TLTypeError("Array index must be an integer", node.line, node.column)
            if index < 0 or index >= len(obj):
                raise TLIndexError(
                    f"Index {index} out of range (length {len(obj)})",
                    node.line, node.column,
                )
            obj[index] = value
        elif isinstance(obj, dict):
            obj[index] = value
        else:
            raise TLTypeError(
                f"Cannot index {type_name(obj)}",
                node.line, node.column,
            )
        return value

    def _wrap_user_functions(self, args, node):
        """Wrap UserFunction args in Python callables for builtins."""
        wrapped = []
        for arg in args:
            if isinstance(arg, UserFunction):
                def make_wrapper(func):
                    def wrapper(*a):
                        return self._call_user_function(func, list(a), node)
                    return wrapper
                wrapped.append(make_wrapper(arg))
            else:
                wrapped.append(arg)
        return wrapped

    def visit_CallExpression(self, node: CallExpression, env):
        callee = self.execute(node.callee, env)
        args = [self.execute(arg, env) for arg in node.arguments]

        if isinstance(callee, TinyLangCallable):
            # Wrap UserFunction args so builtins can call them
            wrapped_args = self._wrap_user_functions(args, node)
            try:
                return callee(*wrapped_args)
            except (TLRuntimeError, TLTypeError, TLIndexError, DivisionByZeroError):
                raise
            except RecursionError:
                raise TLRuntimeError(
                    f"Maximum call depth exceeded",
                    node.line, node.column,
                )
            except Exception as e:
                raise TLRuntimeError(str(e), node.line, node.column)

        if isinstance(callee, UserFunction):
            return self._call_user_function(callee, args, node)

        raise TLTypeError(
            f"'{type_name(callee)}' is not callable",
            node.line, node.column,
        )

    def _call_user_function(self, func: UserFunction, args: list, node) -> object:
        if self.call_depth >= MAX_CALL_DEPTH:
            raise TLRuntimeError(
                f"Maximum call depth ({MAX_CALL_DEPTH}) exceeded",
                node.line, node.column,
            )

        # Build parameter list with defaults
        min_params = sum(1 for d in func.defaults if d is None)
        max_params = len(func.params)

        if len(args) < min_params or len(args) > max_params:
            raise TLRuntimeError(
                f"Function '{func.name}' expects {min_params}-{max_params} arguments, got {len(args)}",
                node.line, node.column,
            )

        # Create call environment from closure
        call_env = func.closure_env.child(f"call:{func.name}")

        for i, param in enumerate(func.params):
            if i < len(args):
                call_env.define(param, args[i])
            else:
                # Use default value — evaluate in closure environment
                default_node = func.defaults[i]
                if default_node is not None:
                    default_val = self.execute(default_node, func.closure_env)
                    call_env.define(param, default_val)

        self.call_depth += 1
        try:
            for stmt in func.body:
                self.execute(stmt, call_env)
            return None
        except ReturnSignal as ret:
            return ret.value
        except RecursionError:
            raise TLRuntimeError(
                f"Maximum call depth exceeded",
                node.line, node.column,
            )
        finally:
            self.call_depth -= 1

    def visit_IndexExpression(self, node: IndexExpression, env):
        obj = self.execute(node.obj, env)
        index = self.execute(node.index, env)

        if isinstance(obj, list):
            if not isinstance(index, int):
                raise TLTypeError("Array index must be an integer", node.line, node.column)
            if index < 0:
                index = len(obj) + index
            if index < 0 or index >= len(obj):
                raise TLIndexError(
                    f"Index {index} out of range (length {len(obj)})",
                    node.line, node.column,
                )
            return obj[index]

        if isinstance(obj, dict):
            if index not in obj:
                raise TLIndexError(
                    f"Key {index!r} not found in dict",
                    node.line, node.column,
                )
            return obj[index]

        if isinstance(obj, str):
            if not isinstance(index, int):
                raise TLTypeError("String index must be an integer", node.line, node.column)
            if index < 0:
                index = len(obj) + index
            if index < 0 or index >= len(obj):
                raise TLIndexError(
                    f"Index {index} out of range (length {len(obj)})",
                    node.line, node.column,
                )
            return obj[index]

        raise TLTypeError(
            f"Cannot index {type_name(obj)}",
            node.line, node.column,
        )

    def visit_DotExpression(self, node: DotExpression, env):
        obj = self.execute(node.obj, env)
        attr = node.attribute

        # String methods
        if isinstance(obj, str):
            string_methods = {
                "length": len(obj),
                "upper": TinyLangCallable("upper", lambda: obj.upper(), 0),
                "lower": TinyLangCallable("lower", lambda: obj.lower(), 0),
                "strip": TinyLangCallable("strip", lambda: obj.strip(), 0),
                "split": TinyLangCallable("split", lambda sep=None: obj.split(sep), -1),
                "replace": TinyLangCallable("replace", lambda old, new: obj.replace(old, new), 2),
                "starts_with": TinyLangCallable("starts_with", lambda p: obj.startswith(p), 1),
                "ends_with": TinyLangCallable("ends_with", lambda s: obj.endswith(s), 1),
                "contains": TinyLangCallable("contains", lambda s: s in obj, 1),
                "find": TinyLangCallable("find", lambda s: obj.find(s), 1),
                "chars": TinyLangCallable("chars", lambda: list(obj), 0),
            }
            if attr in string_methods:
                return string_methods[attr]

        # Array methods
        if isinstance(obj, list):
            array_methods = {
                "length": len(obj),
                "push": TinyLangCallable("push", lambda v: obj.append(v) or obj, 1),
                "pop": TinyLangCallable("pop", lambda: obj.pop(), 0),
                "first": obj[0] if obj else None,
                "last": obj[-1] if obj else None,
                "reverse": TinyLangCallable("reverse", lambda: list(reversed(obj)), 0),
                "sort": TinyLangCallable("sort", lambda: sorted(obj), 0),
                "join": TinyLangCallable("join", lambda sep="": sep.join(stringify(x) for x in obj), -1),
                "contains": TinyLangCallable("contains", lambda v: v in obj, 1),
                "index_of": TinyLangCallable("index_of", lambda v: obj.index(v) if v in obj else -1, 1),
            }
            if attr in array_methods:
                return array_methods[attr]

        # Dict methods
        if isinstance(obj, dict):
            dict_methods = {
                "length": len(obj),
                "keys": TinyLangCallable("keys", lambda: list(obj.keys()), 0),
                "values": TinyLangCallable("values", lambda: list(obj.values()), 0),
                "has": TinyLangCallable("has", lambda k: k in obj, 1),
                "get": TinyLangCallable("get", lambda k, default=None: obj.get(k, default), -1),
                "delete": TinyLangCallable("delete", lambda k: obj.pop(k, None), 1),
            }
            if attr in dict_methods:
                return dict_methods[attr]
            # Also allow dict.key access
            if attr in obj:
                return obj[attr]

        raise TLRuntimeError(
            f"'{type_name(obj)}' has no attribute '{attr}'",
            node.line, node.column,
        )

    def visit_PipeExpression(self, node: PipeExpression, env):
        value = self.execute(node.value, env)
        func = self.execute(node.function, env)
        if isinstance(func, TinyLangCallable):
            return func(value)
        if isinstance(func, UserFunction):
            return self._call_user_function(func, [value], node)
        raise TLTypeError(
            f"Pipe target must be a function, got {type_name(func)}",
            node.line, node.column,
        )

    def visit_ArrowFunction(self, node: ArrowFunction, env):
        # Single-expression arrow function
        from .ast_nodes import ReturnStatement as RetStmt
        body = [RetStmt(value=node.body, line=node.line, column=node.column)]
        return UserFunction(
            name="<arrow>",
            params=node.params,
            defaults=[None] * len(node.params),
            body=body,
            closure_env=env,
        )

    # --- Statements ---

    def visit_ExpressionStatement(self, node: ExpressionStatement, env):
        return self.execute(node.expression, env)

    def visit_LetDeclaration(self, node: LetDeclaration, env):
        value = None
        if node.value is not None:
            value = self.execute(node.value, env)
        env.define(node.name, value, is_const=node.is_const)
        return value

    def visit_FunctionDeclaration(self, node: FunctionDeclaration, env):
        func = UserFunction(
            name=node.name,
            params=node.params,
            defaults=node.defaults,
            body=node.body,
            closure_env=env,
        )
        if node.name not in ("<anonymous>", "<arrow>"):
            env.define(node.name, func)
        return func

    def visit_ReturnStatement(self, node: ReturnStatement, env):
        value = None
        if node.value is not None:
            value = self.execute(node.value, env)
        raise ReturnSignal(value)

    def visit_IfStatement(self, node: IfStatement, env):
        condition = self.execute(node.condition, env)
        if is_truthy(condition):
            block_env = env.child("if")
            for stmt in node.then_body:
                self.execute(stmt, block_env)
        elif node.else_body:
            block_env = env.child("else")
            for stmt in node.else_body:
                self.execute(stmt, block_env)
        return None

    def visit_WhileStatement(self, node: WhileStatement, env):
        iterations = 0
        while is_truthy(self.execute(node.condition, env)):
            iterations += 1
            if iterations > MAX_LOOP_ITERATIONS:
                raise TLRuntimeError(
                    f"Loop exceeded maximum iterations ({MAX_LOOP_ITERATIONS})",
                    node.line, node.column,
                )
            loop_env = env.child("while")
            try:
                for stmt in node.body:
                    self.execute(stmt, loop_env)
            except BreakSignal:
                break
            except ContinueSignal:
                continue
        return None

    def visit_ForStatement(self, node: ForStatement, env):
        iterable = self.execute(node.iterable, env)
        if not isinstance(iterable, (list, str)):
            raise TLTypeError(
                f"Cannot iterate over {type_name(iterable)}",
                node.line, node.column,
            )

        for i, item in enumerate(iterable):
            if i >= MAX_LOOP_ITERATIONS:
                raise TLRuntimeError(
                    f"Loop exceeded maximum iterations ({MAX_LOOP_ITERATIONS})",
                    node.line, node.column,
                )
            loop_env = env.child("for")
            loop_env.define(node.variable, item)
            try:
                for stmt in node.body:
                    self.execute(stmt, loop_env)
            except BreakSignal:
                break
            except ContinueSignal:
                continue
        return None

    def visit_BreakStatement(self, node: BreakStatement, env):
        raise BreakSignal()

    def visit_ContinueStatement(self, node: ContinueStatement, env):
        raise ContinueSignal()

    def visit_TryCatchStatement(self, node: TryCatchStatement, env):
        try:
            try_env = env.child("try")
            for stmt in node.try_body:
                self.execute(stmt, try_env)
        except ThrowSignal as thrown:
            catch_env = env.child("catch")
            if node.catch_var:
                catch_env.define(node.catch_var, thrown.value)
            for stmt in node.catch_body:
                self.execute(stmt, catch_env)
        except TLRuntimeError as err:
            catch_env = env.child("catch")
            if node.catch_var:
                catch_env.define(node.catch_var, err.message)
            for stmt in node.catch_body:
                self.execute(stmt, catch_env)
        return None

    def visit_ThrowStatement(self, node: ThrowStatement, env):
        value = self.execute(node.value, env)
        raise ThrowSignal(value, node.line)

    def visit_ImportStatement(self, node: ImportStatement, env):
        module_path = node.module
        if not module_path.endswith(".tl"):
            module_path += ".tl"

        # Resolve relative to current file
        if not os.path.isabs(module_path):
            base_dir = os.path.dirname(os.path.abspath(self.filename))
            module_path = os.path.join(base_dir, module_path)

        if not os.path.exists(module_path):
            from .errors import ImportError
            raise ImportError(
                f"Module not found: {node.module}",
                node.line, node.column,
            )

        try:
            with open(module_path, "r") as f:
                source = f.read()
        except OSError as e:
            from .errors import ImportError
            raise ImportError(str(e), node.line, node.column)

        from .lexer import Lexer
        from .parser import Parser

        lexer = Lexer(source, module_path)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        program = parser.parse()

        module_env = self.global_env.child(f"module:{node.module}")
        # Copy builtins
        for name, val in get_builtins().items():
            module_env.define(name, val)

        module_interp = Interpreter(module_path)
        module_interp.global_env = module_env
        module_interp.run(program, module_env)

        # Import into current environment
        if node.alias:
            # import "module" as m → m becomes a dict of module exports
            exports = {}
            for name, value in module_env.variables.items():
                if name not in get_builtins() and not name.startswith("_"):
                    exports[name] = value
            env.define(node.alias, exports)
        else:
            # import "module" → import all non-private names
            for name, value in module_env.variables.items():
                if name not in get_builtins() and not name.startswith("_"):
                    env.define(name, value)

        return None

    # --- Helpers ---

    def _check_numbers(self, left, right, op: str, node):
        if not isinstance(left, (int, float)) or not isinstance(right, (int, float)):
            raise TLTypeError(
                f"Cannot use '{op}' with {type_name(left)} and {type_name(right)}",
                node.line, node.column,
            )
