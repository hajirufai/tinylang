// Functional programming patterns in TinyLang

// Map, filter, reduce
let numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

print("=== Map, Filter, Reduce ===")
let squares = map((x) => x * x, numbers)
print(format("Squares: {}", squares))

let odds = filter((x) => x % 2 != 0, numbers)
print(format("Odds: {}", odds))

let product = reduce((a, b) => a * b, numbers, 1)
print(format("Product: {}", product))

// Pipeline chaining
print("\n=== Pipeline ===")
let data = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
let even_sum = reduce((a, b) => a + b, filter((x) => x % 2 == 0, data), 0)
print(format("Sum of evens: {}", even_sum))

// Currying (manual)
print("\n=== Currying ===")
fn curry_add(a) {
    return (b) => a + b
}

let add5 = curry_add(5)
let add10 = curry_add(10)
print(format("add5(3) = {}", add5(3)))
print(format("add10(3) = {}", add10(3)))

// Memoization
print("\n=== Memoization ===")
fn memoize(func) {
    let cache = {}

    fn memoized(n) {
        let key = str(n)
        if has(cache, key) {
            return cache[key]
        }
        let result = func(n)
        cache[key] = result
        return result
    }

    return memoized
}

fn slow_fib(n) {
    if n <= 1 {
        return n
    }
    return fast_fib(n - 1) + fast_fib(n - 2)
}

let fast_fib = memoize(slow_fib)

print("Fibonacci with memoization:")
for i in range(20) {
    let result = fast_fib(i)
    if i > 0 {
        print(format("fib({}) = {}", i, result))
    }
}

// Iterator patterns
print("\n=== Iterator Patterns ===")

fn take(n, arr) {
    return slice(arr, 0, n)
}

fn drop(n, arr) {
    return slice(arr, n)
}

fn flat_map(func, arr) {
    let result = []
    for item in arr {
        let mapped = func(item)
        if type(mapped) == "array" {
            for sub in mapped {
                push(result, sub)
            }
        } else {
            push(result, mapped)
        }
    }
    return result
}

let words = ["hello world", "foo bar", "baz"]
let chars = flat_map((w) => split(w, " "), words)
print(format("Flat mapped: {}", chars))

let first3 = take(3, numbers)
print(format("First 3: {}", first3))

let after3 = drop(3, numbers)
print(format("After 3: {}", after3))

print("\nFunctional programming examples complete ✓")
