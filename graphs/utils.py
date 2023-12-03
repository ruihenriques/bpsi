
import requests

def convert_to_iterable(value):
    if type(value) in [list, tuple]:
        return value
    return [value]

def million_formatter(x, pos):
    return f"{x/1000000:.1f}M"

def request_data(url, json=None):
    
    r = requests.get(url, json=json)
    json = r.json()
    if r.status_code != 200:
        raise Exception(f"Error {r.status_code}: {json['error']}")
    return json