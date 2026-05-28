"""Custom error types for TinyLang."""


class TinyLangError(Exception):
    """Base error for all TinyLang errors."""

    def __init__(self, message: str, line: int = 0, column: int = 0):
        self.message = message
        self.line = line
        self.column = column
        super().__init__(self.format())

    def format(self) -> str:
        location = f" at line {self.line}" if self.line > 0 else ""
        if self.column > 0:
            location += f", column {self.column}"
        return f"{self.__class__.__name__}: {self.message}{location}"


class LexerError(TinyLangError):
    """Error during tokenization."""
    pass


class ParseError(TinyLangError):
    """Error during parsing."""
    pass


class RuntimeError(TinyLangError):
    """Error during interpretation."""
    pass


class TypeError(RuntimeError):
    """Type mismatch error."""
    pass


class NameError(RuntimeError):
    """Undefined variable error."""
    pass


class IndexError(RuntimeError):
    """Index out of bounds error."""
    pass


class DivisionByZeroError(RuntimeError):
    """Division by zero error."""
    pass


class BreakSignal(Exception):
    """Signal for break statement."""
    pass


class ContinueSignal(Exception):
    """Signal for continue statement."""
    pass


class ReturnSignal(Exception):
    """Signal for return statement."""

    def __init__(self, value):
        self.value = value
        super().__init__()


class ThrowSignal(Exception):
    """Signal for throw statement."""

    def __init__(self, value, line: int = 0):
        self.value = value
        self.line = line
        super().__init__()


class ImportError(TinyLangError):
    """Error during module import."""
    pass
