from itertools import chain, combinations
import requests

def convert_to_iterable(value):
    if type(value) in [list, tuple]:
        return value
    if value is None:
        return []
    return [value]

def million_formatter(x, pos):
    return f"{x/1000000:.1f}M"

def request_data(url, json=None):
    r = requests.get(url, json=json)
    try:
        json = r.json()
    except Exception:
        print(r)
    if r.status_code != 200:
        raise Exception(f"Error {r.status_code}: {json['error']}")
    return json

def get_subsets(iterable, min_len=1, max_len=None):
    s = list(iterable)
    if max_len is None:
        max_len = len(s)
    if len(iterable) < min_len or len(iterable) < max_len:
        return []
    return chain.from_iterable(combinations(s, r) for r in range(min_len, max_len+1))