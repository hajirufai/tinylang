"""Built-in functions for TinyLang.

Provides standard library functions available in every TinyLang program:
I/O, type conversions, collection operations, math, and string utilities.
"""

import math
import time
import random


class TinyLangCallable:
    """Wrapper for built-in functions."""

    def __init__(self, name: str, func, arity: int = -1):
        self.name = name
        self.func = func
        self.arity = arity  # -1 means variadic

    def __repr__(self):
        return f"<builtin {self.name}>"

    def __call__(self, *args):
        return self.func(*args)


class UserFunction:
    """Wrapper for user-defined functions (captures closure environment)."""

    def __init__(self, name, params, defaults, body, closure_env):
        self.name = name
        self.params = params
        self.defaults = defaults
        self.body = body
        self.closure_env = closure_env

    def __repr__(self):
        return f"<fn {self.name}>"


def _builtin_print(*args):
    parts = []
    for a in args:
        parts.append(stringify(a))
    print(" ".join(parts))
    return None


def _builtin_println(*args):
    _builtin_print(*args)
    return None


def _builtin_input(*args):
    prompt = args[0] if args else ""
    return input(stringify(prompt))


def _builtin_len(obj):
    if isinstance(obj, (str, list)):
        return len(obj)
    if isinstance(obj, dict):
        return len(obj)
    from .errors import TypeError
    raise TypeError(f"len() expects string, array, or dict, got {type_name(obj)}")


def _builtin_type(obj):
    return type_name(obj)


def _builtin_str(obj):
    return stringify(obj)


def _builtin_int(obj):
    if isinstance(obj, bool):
        return 1 if obj else 0
    if isinstance(obj, (int, float)):
        return int(obj)
    if isinstance(obj, str):
        try:
            return int(obj)
        except ValueError:
            from .errors import RuntimeError
            raise RuntimeError(f"Cannot convert '{obj}' to int")
    from .errors import TypeError
    raise TypeError(f"Cannot convert {type_name(obj)} to int")


def _builtin_float(obj):
    if isinstance(obj, bool):
        return 1.0 if obj else 0.0
    if isinstance(obj, (int, float)):
        return float(obj)
    if isinstance(obj, str):
        try:
            return float(obj)
        except ValueError:
            from .errors import RuntimeError
            raise RuntimeError(f"Cannot convert '{obj}' to float")
    from .errors import TypeError
    raise TypeError(f"Cannot convert {type_name(obj)} to float")


def _builtin_bool(obj):
    return is_truthy(obj)


def _builtin_range(*args):
    if len(args) == 1:
        return list(range(int(args[0])))
    elif len(args) == 2:
        return list(range(int(args[0]), int(args[1])))
    elif len(args) == 3:
        return list(range(int(args[0]), int(args[1]), int(args[2])))
    from .errors import RuntimeError
    raise RuntimeError("range() takes 1 to 3 arguments")


def _builtin_push(arr, value):
    if not isinstance(arr, list):
        from .errors import TypeError
        raise TypeError("push() expects an array")
    arr.append(value)
    return arr


def _builtin_pop(arr):
    if not isinstance(arr, list):
        from .errors import TypeError
        raise TypeError("pop() expects an array")
    if not arr:
        from .errors import IndexError
        raise IndexError("pop() on empty array")
    return arr.pop()


def _builtin_insert(arr, index, value):
    if not isinstance(arr, list):
        from .errors import TypeError
        raise TypeError("insert() expects an array")
    arr.insert(int(index), value)
    return arr


def _builtin_remove(arr, value):
    if not isinstance(arr, list):
        from .errors import TypeError
        raise TypeError("remove() expects an array")
    arr.remove(value)
    return arr


def _builtin_slice(obj, start=None, end=None):
    if isinstance(obj, (str, list)):
        s = int(start) if start is not None else None
        e = int(end) if end is not None else None
        return obj[s:e]
    from .errors import TypeError
    raise TypeError("slice() expects string or array")


def _builtin_keys(d):
    if not isinstance(d, dict):
        from .errors import TypeError
        raise TypeError("keys() expects a dict")
    return list(d.keys())


def _builtin_values(d):
    if not isinstance(d, dict):
        from .errors import TypeError
        raise TypeError("values() expects a dict")
    return list(d.values())


def _builtin_has(d, key):
    if not isinstance(d, dict):
        from .errors import TypeError
        raise TypeError("has() expects a dict")
    return key in d


def _builtin_delete(d, key):
    if not isinstance(d, dict):
        from .errors import TypeError
        raise TypeError("delete() expects a dict")
    if key in d:
        del d[key]
    return d


def _builtin_map(func, arr):
    if not isinstance(arr, list):
        from .errors import TypeError
        raise TypeError("map() expects an array")
    return [func(item) for item in arr]


def _builtin_filter(func, arr):
    if not isinstance(arr, list):
        from .errors import TypeError
        raise TypeError("filter() expects an array")
    return [item for item in arr if is_truthy(func(item))]


def _builtin_reduce(func, arr, initial=None):
    if not isinstance(arr, list):
        from .errors import TypeError
        raise TypeError("reduce() expects an array")
    if not arr and initial is None:
        from .errors import RuntimeError
        raise RuntimeError("reduce() on empty array with no initial value")
    it = iter(arr)
    acc = initial if initial is not None else next(it)
    for item in it:
        acc = func(acc, item)
    return acc


def _builtin_sorted(arr, reverse=False):
    if not isinstance(arr, list):
        from .errors import TypeError
        raise TypeError("sorted() expects an array")
    rev = is_truthy(reverse) if reverse is not None else False
    return sorted(arr, reverse=rev)


def _builtin_reversed(arr):
    if isinstance(arr, list):
        return list(reversed(arr))
    if isinstance(arr, str):
        return arr[::-1]
    from .errors import TypeError
    raise TypeError("reversed() expects an array or string")


def _builtin_join(arr, sep=""):
    if not isinstance(arr, list):
        from .errors import TypeError
        raise TypeError("join() expects an array")
    return str(sep).join(stringify(x) for x in arr)


def _builtin_split(s, sep=None):
    if not isinstance(s, str):
        from .errors import TypeError
        raise TypeError("split() expects a string")
    if sep == "":
        return list(s)  # Split into characters
    return s.split(sep)


def _builtin_replace(s, old, new):
    if not isinstance(s, str):
        from .errors import TypeError
        raise TypeError("replace() expects a string")
    return s.replace(str(old), str(new))


def _builtin_strip(s):
    if not isinstance(s, str):
        from .errors import TypeError
        raise TypeError("strip() expects a string")
    return s.strip()


def _builtin_upper(s):
    if not isinstance(s, str):
        from .errors import TypeError
        raise TypeError("upper() expects a string")
    return s.upper()


def _builtin_lower(s):
    if not isinstance(s, str):
        from .errors import TypeError
        raise TypeError("lower() expects a string")
    return s.lower()


def _builtin_starts_with(s, prefix):
    if not isinstance(s, str):
        from .errors import TypeError
        raise TypeError("starts_with() expects a string")
    return s.startswith(str(prefix))


def _builtin_ends_with(s, suffix):
    if not isinstance(s, str):
        from .errors import TypeError
        raise TypeError("ends_with() expects a string")
    return s.endswith(str(suffix))


def _builtin_contains(obj, value):
    if isinstance(obj, str):
        return str(value) in obj
    if isinstance(obj, list):
        return value in obj
    if isinstance(obj, dict):
        return value in obj
    from .errors import TypeError
    raise TypeError("contains() expects string, array, or dict")


def _builtin_format(template, *args):
    if not isinstance(template, str):
        from .errors import TypeError
        raise TypeError("format() expects a string template")
    parts = template.split("{}")
    result = parts[0]
    for i, arg in enumerate(args):
        if i + 1 < len(parts):
            result += stringify(arg) + parts[i + 1]
    return result


def _builtin_abs(x):
    if isinstance(x, (int, float)):
        return abs(x)
    from .errors import TypeError
    raise TypeError("abs() expects a number")


def _builtin_min(*args):
    if len(args) == 1 and isinstance(args[0], list):
        return min(args[0])
    return min(args)


def _builtin_max(*args):
    if len(args) == 1 and isinstance(args[0], list):
        return max(args[0])
    return max(args)


def _builtin_sum(arr):
    if not isinstance(arr, list):
        from .errors import TypeError
        raise TypeError("sum() expects an array")
    return sum(arr)


def _builtin_round(x, decimals=0):
    return round(float(x), int(decimals))


def _builtin_floor(x):
    return math.floor(float(x))


def _builtin_ceil(x):
    return math.ceil(float(x))


def _builtin_sqrt(x):
    return math.sqrt(float(x))


def _builtin_log(x, base=None):
    if base is not None:
        return math.log(float(x), float(base))
    return math.log(float(x))


def _builtin_sin(x):
    return math.sin(float(x))


def _builtin_cos(x):
    return math.cos(float(x))


def _builtin_tan(x):
    return math.tan(float(x))


def _builtin_random():
    return random.random()


def _builtin_randint(a, b):
    return random.randint(int(a), int(b))


def _builtin_time():
    return time.time()


def _builtin_sleep(seconds):
    time.sleep(float(seconds))
    return None


def _builtin_enumerate(arr):
    if not isinstance(arr, list):
        from .errors import TypeError
        raise TypeError("enumerate() expects an array")
    return [list(pair) for pair in enumerate(arr)]


def _builtin_zip(*arrays):
    for a in arrays:
        if not isinstance(a, list):
            from .errors import TypeError
            raise TypeError("zip() expects arrays")
    return [list(group) for group in zip(*arrays)]


def _builtin_char(code):
    return chr(int(code))


def _builtin_ord(ch):
    if not isinstance(ch, str) or len(ch) != 1:
        from .errors import TypeError
        raise TypeError("ord() expects a single character string")
    return ord(ch)


def _builtin_typeof(obj):
    return type_name(obj)


# --- Helpers ---

def type_name(obj) -> str:
    if obj is None:
        return "null"
    if isinstance(obj, bool):
        return "bool"
    if isinstance(obj, int):
        return "int"
    if isinstance(obj, float):
        return "float"
    if isinstance(obj, str):
        return "string"
    if isinstance(obj, list):
        return "array"
    if isinstance(obj, dict):
        return "dict"
    if isinstance(obj, (TinyLangCallable, UserFunction)):
        return "function"
    return "unknown"


def stringify(obj) -> str:
    if obj is None:
        return "null"
    if isinstance(obj, bool):
        return "true" if obj else "false"
    if isinstance(obj, float):
        if obj == int(obj):
            return str(int(obj))
        return str(obj)
    if isinstance(obj, int):
        return str(obj)
    if isinstance(obj, str):
        return obj
    if isinstance(obj, list):
        items = ", ".join(repr_value(x) for x in obj)
        return f"[{items}]"
    if isinstance(obj, dict):
        pairs = ", ".join(f"{repr_value(k)}: {repr_value(v)}" for k, v in obj.items())
        return "{" + pairs + "}"
    if isinstance(obj, (TinyLangCallable, UserFunction)):
        return repr(obj)
    return str(obj)


def repr_value(obj) -> str:
    if isinstance(obj, str):
        return f'"{obj}"'
    return stringify(obj)


def is_truthy(obj) -> bool:
    if obj is None:
        return False
    if isinstance(obj, bool):
        return obj
    if isinstance(obj, int):
        return obj != 0
    if isinstance(obj, float):
        return obj != 0.0
    if isinstance(obj, str):
        return len(obj) > 0
    if isinstance(obj, list):
        return len(obj) > 0
    if isinstance(obj, dict):
        return len(obj) > 0
    return True


def get_builtins() -> dict:
    """Return a dict of all built-in functions."""
    return {
        # I/O
        "print": TinyLangCallable("print", _builtin_print, -1),
        "println": TinyLangCallable("println", _builtin_println, -1),
        "input": TinyLangCallable("input", _builtin_input, -1),

        # Type conversions
        "type": TinyLangCallable("type", _builtin_type, 1),
        "typeof": TinyLangCallable("typeof", _builtin_typeof, 1),
        "str": TinyLangCallable("str", _builtin_str, 1),
        "int": TinyLangCallable("int", _builtin_int, 1),
        "float": TinyLangCallable("float", _builtin_float, 1),
        "bool": TinyLangCallable("bool", _builtin_bool, 1),

        # Collections
        "len": TinyLangCallable("len", _builtin_len, 1),
        "range": TinyLangCallable("range", _builtin_range, -1),
        "push": TinyLangCallable("push", _builtin_push, 2),
        "pop": TinyLangCallable("pop", _builtin_pop, 1),
        "insert": TinyLangCallable("insert", _builtin_insert, 3),
        "remove": TinyLangCallable("remove", _builtin_remove, 2),
        "slice": TinyLangCallable("slice", _builtin_slice, -1),
        "keys": TinyLangCallable("keys", _builtin_keys, 1),
        "values": TinyLangCallable("values", _builtin_values, 1),
        "has": TinyLangCallable("has", _builtin_has, 2),
        "delete": TinyLangCallable("delete", _builtin_delete, 2),

        # Functional
        "map": TinyLangCallable("map", _builtin_map, 2),
        "filter": TinyLangCallable("filter", _builtin_filter, 2),
        "reduce": TinyLangCallable("reduce", _builtin_reduce, -1),
        "enumerate": TinyLangCallable("enumerate", _builtin_enumerate, 1),
        "zip": TinyLangCallable("zip", _builtin_zip, -1),
        "sorted": TinyLangCallable("sorted", _builtin_sorted, -1),
        "reversed": TinyLangCallable("reversed", _builtin_reversed, 1),

        # String
        "join": TinyLangCallable("join", _builtin_join, -1),
        "split": TinyLangCallable("split", _builtin_split, -1),
        "replace": TinyLangCallable("replace", _builtin_replace, 3),
        "strip": TinyLangCallable("strip", _builtin_strip, 1),
        "upper": TinyLangCallable("upper", _builtin_upper, 1),
        "lower": TinyLangCallable("lower", _builtin_lower, 1),
        "starts_with": TinyLangCallable("starts_with", _builtin_starts_with, 2),
        "ends_with": TinyLangCallable("ends_with", _builtin_ends_with, 2),
        "contains": TinyLangCallable("contains", _builtin_contains, 2),
        "format": TinyLangCallable("format", _builtin_format, -1),
        "char": TinyLangCallable("char", _builtin_char, 1),
        "ord": TinyLangCallable("ord", _builtin_ord, 1),

        # Math
        "abs": TinyLangCallable("abs", _builtin_abs, 1),
        "min": TinyLangCallable("min", _builtin_min, -1),
        "max": TinyLangCallable("max", _builtin_max, -1),
        "sum": TinyLangCallable("sum", _builtin_sum, 1),
        "round": TinyLangCallable("round", _builtin_round, -1),
        "floor": TinyLangCallable("floor", _builtin_floor, 1),
        "ceil": TinyLangCallable("ceil", _builtin_ceil, 1),
        "sqrt": TinyLangCallable("sqrt", _builtin_sqrt, 1),
        "log": TinyLangCallable("log", _builtin_log, -1),
        "sin": TinyLangCallable("sin", _builtin_sin, 1),
        "cos": TinyLangCallable("cos", _builtin_cos, 1),
        "tan": TinyLangCallable("tan", _builtin_tan, 1),
        "random": TinyLangCallable("random", _builtin_random, 0),
        "randint": TinyLangCallable("randint", _builtin_randint, 2),

        # Utility
        "time": TinyLangCallable("time", _builtin_time, 0),
        "sleep": TinyLangCallable("sleep", _builtin_sleep, 1),
    }
