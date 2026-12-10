import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
BASE = "http://127.0.0.1:8000"
class APIError(RuntimeError):
    pass
def request(path, payload=None):
    data = None if payload is None else json.dumps(payload, allow_nan=False).encode("utf-8")
    req = Request(BASE + path, data=data, headers={"Content-Type":"application/json"})
    try:
        with urlopen(req, timeout=30) as response:
            return json.load(response)
    except HTTPError as exc:
        raise APIError(f"HTTP {exc.code}: {exc.read().decode(errors='replace')}") from exc
    except (URLError, TimeoutError, ValueError) as exc:
        raise APIError(f"Falha na comunicação: {exc}") from exc
def predict(payload):
    return request("/predict", payload)
