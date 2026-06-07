// Closures and first-class functions in TinyLang

// Counter using closure
fn make_counter(start) {
    let count = start
    fn increment() {
        count = count + 1
        return count
    }
    return increment
}

let counter = make_counter(0)
print("Counter:")
print(counter())  // 1
print(counter())  // 2
print(counter())  // 3

// Function factory
fn make_multiplier(factor) {
    return (x) => x * factor
}

let double = make_multiplier(2)
let triple = make_multiplier(3)

print("\nMultipliers:")
print(format("double(5) = {}", double(5)))   // 10
print(format("triple(5) = {}", triple(5)))   // 15

// Higher-order functions
let numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

let evens = filter((n) => n % 2 == 0, numbers)
print(format("\nEvens: {}", evens))

let doubled = map((n) => n * 2, numbers)
print(format("Doubled: {}", doubled))

let total = reduce((acc, n) => acc + n, numbers, 0)
print(format("Sum: {}", total))

// Pipeline operator
print("\nPipeline:")
let result = [1, 2, 3, 4, 5] |> sum |> str
print("Sum via pipe: " + result)

// Compose functions
fn compose(f, g) {
    return (x) => f(g(x))
}

let abs_double = compose(double, abs)
print(format("\nabs_double(-5) = {}", abs_double(-5)))  // 10
