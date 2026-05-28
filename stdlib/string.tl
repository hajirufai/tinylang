// TinyLang Standard Library — String utilities

fn repeat(s, n) {
    return s * n
}

fn pad_left(s, width, ch) {
    let padding = width - len(s)
    if padding <= 0 {
        return s
    }
    return repeat(ch, padding) + s
}

fn pad_right(s, width, ch) {
    let padding = width - len(s)
    if padding <= 0 {
        return s
    }
    return s + repeat(ch, padding)
}

fn center(s, width, ch) {
    let total_pad = width - len(s)
    if total_pad <= 0 {
        return s
    }
    let left = floor(total_pad / 2)
    let right = total_pad - left
    return repeat(ch, left) + s + repeat(ch, right)
}

fn capitalize(s) {
    if len(s) == 0 {
        return s
    }
    return upper(s[0]) + slice(s, 1)
}

fn title_case(s) {
    let words = split(s, " ")
    let result = []
    for word in words {
        push(result, capitalize(word))
    }
    return join(result, " ")
}

fn is_digit(s) {
    if len(s) == 0 {
        return false
    }
    for ch in split(s, "") {
        let code = ord(ch)
        if code < 48 or code > 57 {
            return false
        }
    }
    return true
}

fn is_alpha(s) {
    if len(s) == 0 {
        return false
    }
    for ch in split(s, "") {
        let code = ord(ch)
        let is_upper = code >= 65 and code <= 90
        let is_lower = code >= 97 and code <= 122
        if not is_upper and not is_lower {
            return false
        }
    }
    return true
}

fn count_occurrences(s, sub) {
    let count = 0
    let parts = split(s, sub)
    return len(parts) - 1
}

fn truncate(s, max_len, suffix) {
    if len(s) <= max_len {
        return s
    }
    return slice(s, 0, max_len - len(suffix)) + suffix
}
