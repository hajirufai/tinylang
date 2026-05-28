"""Environment (scope) management for TinyLang.

Implements lexical scoping with a chain of environments.
Each scope has a reference to its parent, enabling variable lookup
up the scope chain (closures capture their defining environment).
"""

from .errors import NameError, RuntimeError as TLRuntimeError


class Environment:
    """A single scope level with variable bindings."""

    def __init__(self, parent=None, name: str = "global"):
        self.parent = parent
        self.name = name
        self.variables: dict[str, object] = {}
        self.constants: set[str] = set()

    def define(self, name: str, value, is_const: bool = False):
        """Define a new variable in the current scope."""
        if name in self.variables and name in self.constants:
            raise TLRuntimeError(f"Cannot reassign constant '{name}'")
        self.variables[name] = value
        if is_const:
            self.constants.add(name)

    def get(self, name: str, line: int = 0, column: int = 0):
        """Look up a variable, walking up the scope chain."""
        if name in self.variables:
            return self.variables[name]
        if self.parent is not None:
            return self.parent.get(name, line, column)
        raise NameError(f"Undefined variable '{name}'", line, column)

    def set(self, name: str, value, line: int = 0, column: int = 0):
        """Set an existing variable's value. Walks up scope chain."""
        if name in self.variables:
            if name in self.constants:
                raise TLRuntimeError(
                    f"Cannot reassign constant '{name}'", line, column
                )
            self.variables[name] = value
            return
        if self.parent is not None:
            self.parent.set(name, value, line, column)
            return
        raise NameError(f"Undefined variable '{name}'", line, column)

    def has(self, name: str) -> bool:
        """Check if a variable exists in this scope or any parent."""
        if name in self.variables:
            return True
        if self.parent is not None:
            return self.parent.has(name)
        return False

    def child(self, name: str = "block") -> "Environment":
        """Create a child scope."""
        return Environment(parent=self, name=name)

    def __repr__(self):
        keys = list(self.variables.keys())
        return f"Environment({self.name}, vars={keys})"
