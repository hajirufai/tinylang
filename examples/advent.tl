// Advent of Code-style problems in TinyLang
// Demonstrates TinyLang's problem-solving capabilities

// --- Problem 1: FizzBuzz ---
print("=== FizzBuzz ===")
fn fizzbuzz(n) {
    let results = []
    for i in range(1, n + 1) {
        if i % 15 == 0 {
            push(results, "FizzBuzz")
        } else if i % 3 == 0 {
            push(results, "Fizz")
        } else if i % 5 == 0 {
            push(results, "Buzz")
        } else {
            push(results, str(i))
        }
    }
    return results
}
print(join(fizzbuzz(20), ", "))

// --- Problem 2: Caesar Cipher ---
print("\n=== Caesar Cipher ===")
fn caesar_encrypt(text, shift) {
    let result = []
    for ch in split(text, "") {
        let code = ord(ch)
        if code >= 65 and code <= 90 {
            // Uppercase
            push(result, char(((code - 65 + shift) % 26) + 65))
        } else if code >= 97 and code <= 122 {
            // Lowercase
            push(result, char(((code - 97 + shift) % 26) + 97))
        } else {
            push(result, ch)
        }
    }
    return join(result, "")
}

fn caesar_decrypt(text, shift) {
    return caesar_encrypt(text, 26 - shift)
}

let message = "Hello World"
let encrypted = caesar_encrypt(message, 13)
let decrypted = caesar_decrypt(encrypted, 13)
print(format("Original:  {}", message))
print(format("Encrypted: {}", encrypted))
print(format("Decrypted: {}", decrypted))

// --- Problem 3: Palindrome Check ---
print("\n=== Palindrome ===")
fn is_palindrome(s) {
    let cleaned = lower(s)
    let chars = []
    for ch in split(cleaned, "") {
        let code = ord(ch)
        if (code >= 97 and code <= 122) or (code >= 48 and code <= 57) {
            push(chars, ch)
        }
    }
    let forward = join(chars, "")
    let backward = join(reversed(chars), "")
    return forward == backward
}

let tests = ["racecar", "hello", "A man a plan a canal Panama", "level", "world"]
for word in tests {
    let result = is_palindrome(word)
    let mark = "✓"
    if not result {
        mark = "✗"
    }
    print(format("  {} '{}' is palindrome: {}", mark, word, result))
}

// --- Problem 4: Matrix operations ---
print("\n=== Matrix Transpose ===")
fn transpose(matrix) {
    let rows = len(matrix)
    let cols = len(matrix[0])
    let result = []
    for j in range(cols) {
        let row = []
        for i in range(rows) {
            push(row, matrix[i][j])
        }
        push(result, row)
    }
    return result
}

let matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
print("Original:")
for row in matrix {
    print(format("  {}", row))
}
let transposed = transpose(matrix)
print("Transposed:")
for row in transposed {
    print(format("  {}", row))
}

// --- Problem 5: Word frequency ---
print("\n=== Word Frequency ===")
fn word_count(text) {
    let words = split(lower(text), " ")
    let counts = {}
    for word in words {
        let w = strip(word)
        if len(w) > 0 {
            if has(counts, w) {
                counts[w] = counts[w] + 1
            } else {
                counts[w] = 1
            }
        }
    }
    return counts
}

let text = "the quick brown fox jumps over the lazy dog the fox"
let freq = word_count(text)
print(format("Text: {}", text))
for word in keys(freq) {
    print(format("  '{}': {}", word, freq[word]))
}

print("\nAll problems solved ✓")
