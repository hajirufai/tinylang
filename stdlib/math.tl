// TinyLang Standard Library — Math utilities

fn clamp(value, low, high) {
    if value < low {
        return low
    }
    if value > high {
        return high
    }
    return value
}

fn lerp(a, b, t) {
    return a + (b - a) * t
}

fn factorial(n) {
    if n <= 1 {
        return 1
    }
    let result = 1
    for i in range(2, n + 1) {
        result = result * i
    }
    return result
}

fn gcd(a, b) {
    while b != 0 {
        let temp = b
        b = a % b
        a = temp
    }
    return abs(a)
}

fn lcm(a, b) {
    return abs(a * b) / gcd(a, b)
}

fn is_prime(n) {
    if n < 2 {
        return false
    }
    if n < 4 {
        return true
    }
    if n % 2 == 0 or n % 3 == 0 {
        return false
    }
    let i = 5
    while i * i <= n {
        if n % i == 0 or n % (i + 2) == 0 {
            return false
        }
        i = i + 6
    }
    return true
}

fn fibonacci(n) {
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

fn power(base, exp) {
    return base ** exp
}

fn average(arr) {
    if len(arr) == 0 {
        return 0
    }
    return sum(arr) / len(arr)
}

fn median(arr) {
    let s = sorted(arr)
    let n = len(s)
    if n == 0 {
        return 0
    }
    if n % 2 == 1 {
        return s[floor(n / 2)]
    }
    return (s[n / 2 - 1] + s[n / 2]) / 2
}
