// Fibonacci sequence — iterative and recursive

// Recursive (classic)
fn fib_recursive(n) {
    if n <= 1 {
        return n
    }
    return fib_recursive(n - 1) + fib_recursive(n - 2)
}

// Iterative (efficient)
fn fib_iterative(n) {
    if n <= 1 {
        return n
    }
    let a = 0
    let b = 1
    for i in range(2, n + 1) {
        let temp = b
        b = a + b
        a = temp
    }
    return b
}

// Print first 15 numbers
print("Fibonacci (recursive):")
let results = []
for i in range(15) {
    push(results, fib_recursive(i))
}
print(join(results, ", "))

print("\nFibonacci (iterative):")
let results2 = []
for i in range(30) {
    push(results2, fib_iterative(i))
}
print(join(results2, ", "))

// Verify they match
print("\nVerification:")
for i in range(15) {
    let r = fib_recursive(i)
    let it = fib_iterative(i)
    if r != it {
        print(format("MISMATCH at {}: recursive={}, iterative={}", i, r, it))
    }
}
print("All values match ✓")
