// Error handling in TinyLang

// Basic try/catch
print("=== Basic Error Handling ===")
try {
    let result = 10 / 0
} catch err {
    print(format("Caught: {}", err))
}

// Custom errors with throw
print("\n=== Custom Errors ===")
fn divide(a, b) {
    if b == 0 {
        throw "Division by zero is not allowed"
    }
    return a / b
}

try {
    print(divide(10, 2))    // works fine
    print(divide(10, 0))    // throws
} catch err {
    print(format("Error: {}", err))
}

// Nested try/catch
print("\n=== Nested Error Handling ===")
try {
    try {
        throw "inner error"
    } catch inner {
        print(format("Inner caught: {}", inner))
        throw "re-thrown from inner"
    }
} catch outer {
    print(format("Outer caught: {}", outer))
}

// Error in functions
print("\n=== Function Error Propagation ===")
fn safe_parse_int(s) {
    try {
        return int(s)
    } catch err {
        return null
    }
}

let valid = safe_parse_int("42")
let invalid = safe_parse_int("hello")
print(format("Parse '42': {}", valid))
print(format("Parse 'hello': {}", invalid))

// Array bounds checking
print("\n=== Array Bounds ===")
let arr = [10, 20, 30]
try {
    print(arr[5])
} catch err {
    print(format("Caught: {}", err))
}

// Error with structured data
print("\n=== Structured Errors ===")
fn validate_age(age) {
    if type(age) != "int" {
        throw {"type": "TypeError", "message": "Age must be an integer"}
    }
    if age < 0 or age > 150 {
        throw {"type": "ValueError", "message": format("Invalid age: {}", age)}
    }
    return true
}

try {
    validate_age(200)
} catch err {
    print(format("Error type: {}", err["type"]))
    print(format("Message: {}", err["message"]))
}

print("\nAll error handling tests passed ✓")
