// Data structures and algorithms in TinyLang

// --- Stack (using arrays) ---
fn make_stack() {
    let items = []

    fn stack_push(val) {
        push(items, val)
    }

    fn stack_pop() {
        return pop(items)
    }

    fn stack_peek() {
        if len(items) == 0 {
            return null
        }
        return items[len(items) - 1]
    }

    fn stack_size() {
        return len(items)
    }

    fn stack_empty() {
        return len(items) == 0
    }

    return {
        "push": stack_push,
        "pop": stack_pop,
        "peek": stack_peek,
        "size": stack_size,
        "empty": stack_empty,
    }
}

print("=== Stack ===")
let stack = make_stack()
stack["push"](10)
stack["push"](20)
stack["push"](30)
print(format("Top: {}", stack["peek"]()))
print(format("Size: {}", stack["size"]()))
print(format("Popped: {}", stack["pop"]()))
print(format("Top after pop: {}", stack["peek"]()))

// --- Linked list simulation ---
fn make_list() {
    let nodes = []

    fn list_append(val) {
        push(nodes, val)
    }

    fn list_get(index) {
        return nodes[index]
    }

    fn list_length() {
        return len(nodes)
    }

    fn list_to_array() {
        return nodes
    }

    fn list_reverse() {
        return reversed(nodes)
    }

    return {
        "append": list_append,
        "get": list_get,
        "length": list_length,
        "to_array": list_to_array,
        "reverse": list_reverse,
    }
}

print("\n=== Linked List ===")
let ll = make_list()
ll["append"]("hello")
ll["append"]("world")
ll["append"]("!")
print(format("Length: {}", ll["length"]()))
print(format("Items: {}", ll["to_array"]()))
print(format("Reversed: {}", ll["reverse"]()))

// --- Binary search ---
fn binary_search(arr, target) {
    let low = 0
    let high = len(arr) - 1

    while low <= high {
        let mid = floor((low + high) / 2)
        let val = arr[mid]

        if val == target {
            return mid
        } else if val < target {
            low = mid + 1
        } else {
            high = mid - 1
        }
    }
    return -1
}

print("\n=== Binary Search ===")
let sorted_arr = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]
print(format("Array: {}", sorted_arr))
print(format("Search 23: index {}", binary_search(sorted_arr, 23)))
print(format("Search 99: index {}", binary_search(sorted_arr, 99)))

// --- Bubble sort ---
fn bubble_sort(arr) {
    let n = len(arr)
    let result = slice(arr, 0)  // copy
    for i in range(n) {
        for j in range(0, n - i - 1) {
            if result[j] > result[j + 1] {
                let temp = result[j]
                result[j] = result[j + 1]
                result[j + 1] = temp
            }
        }
    }
    return result
}

print("\n=== Bubble Sort ===")
let unsorted = [64, 34, 25, 12, 22, 11, 90]
print(format("Before: {}", unsorted))
print(format("After:  {}", bubble_sort(unsorted)))

// --- Hash map simulation ---
print("\n=== Hash Map ===")
let student = {
    "name": "Haji Rufai",
    "age": 25,
    "skills": ["Python", "SQL", "Cloud"],
    "location": "Mombasa, Kenya",
}

print(format("Name: {}", student["name"]))
print(format("Skills: {}", join(student["skills"], ", ")))

// Add a new field
student["gpa"] = 3.8
print(format("GPA: {}", student["gpa"]))

// Iterate over keys
print("\nAll fields:")
for key in keys(student) {
    print(format("  {}: {}", key, student[key]))
}
