def solve(numbers, target):
    left, right = 0, len(numbers)
    while left < right:
        middle = (left + right) // 2
        if numbers[middle] < target:
            left = middle + 1
        else:
            right = middle
    return left if left < len(numbers) and numbers[left] == target else -1
