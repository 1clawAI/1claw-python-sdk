"""Requests sent the way the API spec describes them."""

import json

import httpx
import pytest
import respx

from oneclaw import create_client

BASE = "https://api.1claw.co"


def _send(method, path, call):
    route = respx.route(method=method, url__startswith=f"{BASE}{path}").mock(
        return_value=httpx.Response(200, json={})
    )
    call(create_client(token="tok"))  # nosec B106
    return route.calls.last.request


def _body(request):
    return json.loads(request.content)


@respx.mock
def test_subscribe_sends_the_tier():
    sent = _send("POST", "/v1/billing/subscribe", lambda c: c.billing.subscribe("team", "annual"))
    assert _body(sent) == {"tier": "team", "interval": "annual"}


@respx.mock
def test_credit_topup_sends_dollars():
    sent = _send(
        "POST", "/v1/billing/credits/topup", lambda c: c.billing.credit_topup(amount_usd=25)
    )
    assert _body(sent) == {"amount_usd": 25}


@respx.mock
def test_credit_topup_refuses_the_old_cents_argument():
    client = create_client(token="tok")  # nosec B106
    with pytest.raises(TypeError):
        # The old positional call, which has to fail.
        client.billing.credit_topup(500)  # pylint: disable=missing-kwoa,too-many-function-args


@respx.mock
def test_enable_mpc_sends_mpc_custody():
    sent = _send("POST", "/v1/vaults/v1/mpc", lambda c: c.vaults.enable_mpc("v1", "2-of-3"))
    assert _body(sent) == {"mpc_custody": "2-of-3"}


@respx.mock
def test_add_signer_sends_who_the_signer_is():
    sent = _send(
        "POST",
        "/v1/treasury/t1/signers",
        lambda c: c.treasury.add_signer("t1", "0xabc", signer_type="agent", signer_id="a1"),
    )
    assert _body(sent) == {"signer_address": "0xabc", "signer_type": "agent", "signer_id": "a1"}


@respx.mock
def test_remove_signer_takes_the_signer_id():
    sent = _send(
        "DELETE",
        "/v1/treasury/t1/signers/",
        lambda c: c.treasury.remove_signer("t1", signer_id="s1"),
    )
    assert sent.url.path == "/v1/treasury/t1/signers/s1"


@respx.mock
def test_share_passphrase_is_posted():
    sent = _send(
        "POST",
        "/v1/share/s1",
        lambda c: c.sharing.access("s1", passphrase="p\u00e4ss"),  # nosec B106
    )
    assert _body(sent) == {"passphrase": "p\u00e4ss"}  # nosec B105


@respx.mock
def test_share_without_a_passphrase_is_a_get():
    sent = _send("GET", "/v1/share/s1", lambda c: c.sharing.access("s1"))
    assert sent.content == b""


@respx.mock
def test_public_directory_sends_per_page():
    sent = _send("GET", "/v1/agents/directory", lambda c: c.discovery.directory(page_size=5))
    assert dict(sent.url.params) == {"per_page": "5"}


@pytest.mark.parametrize("method", ["get", "get_status"])
@respx.mock
def test_long_poll_outlasts_the_wait(method):
    sent = _send(
        "GET", "/v1/approvals/p1", lambda c: getattr(c.approvals, method)("p1", wait=30)
    )
    assert sent.extensions["timeout"]["read"] == 60.0


@respx.mock
def test_memory_names_are_encoded():
    sent = _send("GET", "/v1/agents/a1/memory/", lambda c: c.memory.get("a1", "n s", "a?b#c/d"))
    assert sent.url.raw_path == b"/v1/agents/a1/memory/n%20s/a%3Fb%23c%2Fd"


@pytest.mark.parametrize("key", [".", ".."])
@respx.mock
def test_memory_refuses_dot_segments(key):
    client = create_client(token="tok")
    with pytest.raises(ValueError):
        client.memory.delete("a1", "notes", key)
