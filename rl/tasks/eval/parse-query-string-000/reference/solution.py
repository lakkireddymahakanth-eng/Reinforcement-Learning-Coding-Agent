from urllib.parse import unquote_plus

def solve(query):
    result = {}
    for pair in query.split('&'):
        if pair:
            key, _, value = pair.partition('=')
            result[unquote_plus(key)] = unquote_plus(value)
    return result
