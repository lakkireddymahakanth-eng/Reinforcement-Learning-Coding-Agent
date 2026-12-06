def solve(tokens):
    stack = []
    for token in tokens:
        if token in {'+', '-', '*'}:
            right, left = stack.pop(), stack.pop()
            stack.append({'+': left + right, '-': left - right,
                          '*': left * right}[token])
        else:
            stack.append(int(token))
    return stack[-1]
