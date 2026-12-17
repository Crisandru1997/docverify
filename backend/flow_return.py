"""Build the browser return URL without interpreting the opaque Flow token."""
from urllib.parse import parse_qsl, urlencode, urlsplit


def return_url(frontend_url: str, token: str) -> str:
    target = urlsplit(frontend_url)
    if target.scheme not in ("https", "http") or not target.hostname:
        raise ValueError("FRONTEND_URL must be an absolute HTTP(S) URL")
    pairs = parse_qsl(target.query, keep_blank_values=True)
    query = [(key, value) for key, value in pairs if key != "token"]
    query.append(("token", token))
    return target._replace(query=urlencode(query)).geturl()
