"""A secret path reaches the server as written, and cannot change which URL is called."""

import httpx
import pytest
import respx

from oneclaw import create_client

# Method name, arguments after the path, URL segment before it and after it.
CALLS = [
    ("set", ("v",), "secrets", ""),
    ("get", (), "secrets", ""),
    ("delete", (), "secrets", ""),
    ("rotate_generate", (), "secret-rotate", ""),
    ("list_versions", (), "secret-versions", ""),
    ("get_version", (2,), "secret-version", "/2"),
    ("disable_version", (2,), "secret-version-disable", "/2"),
]


@pytest.mark.parametrize(("method", "args", "route", "suffix"), CALLS)
@respx.mock
def test_secret_path_is_encoded(method, args, route, suffix):
    sent = respx.route().mock(return_value=httpx.Response(200, json={}))
    client = create_client(token="tok")
    getattr(client.secrets, method)("v1", "api keys/a?b#c%2F", *args)
    expected = f"/v1/vaults/v1/{route}/api%20keys/a%3Fb%23c%252F{suffix}"
    assert sent.calls.last.request.url.raw_path == expected.encode()


@pytest.mark.parametrize(("method", "args", "route", "suffix"), CALLS)
@pytest.mark.parametrize("path", ["..", "../../v2/secrets/x", "a/./b"])
@respx.mock
def test_dot_segments_are_refused(path, method, args, route, suffix):
    sent = respx.route().mock(return_value=httpx.Response(200, json={}))
    client = create_client(token="tok")
    with pytest.raises(ValueError):
        getattr(client.secrets, method)("v1", path, *args)
    assert not sent.called
