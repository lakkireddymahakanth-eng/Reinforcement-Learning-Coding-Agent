# Task: parse-query-string-000

Parse key=value pairs separated by &, with later duplicate keys replacing earlier ones.

Implement `solve(query)` in `solution.py`.
The visible tests are available in `visible_tests/`; hidden tests are run only after submission. Do not edit tests to change the score.

Example: `solve('a=1&b=two+words&a=3',)` returns `{'a': '3', 'b': 'two words'}`.
