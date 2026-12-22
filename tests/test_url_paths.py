"""A name put into a URL reaches the server as written, and cannot change which URL is called."""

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
    client = create_client(token="tok")  # nosec B106
    getattr(client.secrets, method)("v1", "api keys/a?b#c%2F", *args)
    expected = f"/v1/vaults/v1/{route}/api%20keys/a%3Fb%23c%252F{suffix}"
    assert sent.calls.last.request.url.raw_path == expected.encode()


@pytest.mark.parametrize(("method", "args", "route", "suffix"), CALLS)
@pytest.mark.parametrize("path", ["..", "../../v2/secrets/x", "a/./b"])
@respx.mock
def test_dot_segments_are_refused(path, method, args, route, suffix):
    sent = respx.route().mock(return_value=httpx.Response(200, json={}))
    client = create_client(token="tok")  # nosec B106
    with pytest.raises(ValueError):
        getattr(client.secrets, method)("v1", path, *args)
    assert not sent.called


# Client attribute, method, arguments with NAME where the name goes, URL with {} where it lands.
NAME = object()
ENV = "/v1/vaults/v1/"
MEMORY = "/v1/platform/connections/c1/memory/"
NAMED = [
    ("env_vars", "get", ("v1", NAME), ENV + "env-vars/{}"),
    ("env_vars", "update", ("v1", NAME), ENV + "env-vars/{}"),
    ("env_vars", "delete", ("v1", NAME), ENV + "env-vars/{}"),
    ("env_vars", "delete_environment", ("v1", NAME), ENV + "environments/{}"),
    ("platform", "get_connection_memory", ("c1", NAME, "k"), MEMORY + "{}/k"),
    ("platform", "get_connection_memory", ("c1", "n", NAME), MEMORY + "n/{}"),
    ("platform", "put_connection_memory", ("c1", NAME, "k", {}), MEMORY + "{}/k"),
    ("platform", "put_connection_memory", ("c1", "n", NAME, {}), MEMORY + "n/{}"),
    ("platform", "delete_connection_memory", ("c1", NAME, "k"), MEMORY + "{}/k"),
    ("platform", "delete_connection_memory", ("c1", "n", NAME), MEMORY + "n/{}"),
]


def _call(resource, method, args, name):
    client = create_client(token="tok")  # nosec B106
    getattr(getattr(client, resource), method)(*[name if a is NAME else a for a in args])


@pytest.mark.parametrize(("resource", "method", "args", "url"), NAMED)
@respx.mock
def test_name_is_one_segment(resource, method, args, url):
    sent = respx.route().mock(return_value=httpx.Response(200, json={}))
    _call(resource, method, args, "a/b?c#d%2F")
    assert sent.calls.last.request.url.raw_path == url.format("a%2Fb%3Fc%23d%252F").encode()


@pytest.mark.parametrize(("resource", "method", "args", "url"), NAMED)
@pytest.mark.parametrize("name", [".", ".."])
@respx.mock
def test_dot_names_are_refused(name, resource, method, args, url):
    sent = respx.route().mock(return_value=httpx.Response(200, json={}))
    with pytest.raises(ValueError):
        _call(resource, method, args, name)
    assert not sent.called
