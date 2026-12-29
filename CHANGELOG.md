# Changelog

## Unreleased

- **Breaking:** `billing.subscribe(tier, interval)` replaces `price_id`, which the
  API does not accept, so the call could not succeed.
- **Breaking:** `billing.credit_topup(amount_usd=)` replaces `amount_cents`. It is
  keyword-only, so an old call raises instead of reading cents as dollars.
- **Breaking:** `vaults.enable_mpc(vault_id, mpc_custody)` sends the field the API
  reads. `custody_mode` is renamed and `providers` is gone.
- **Breaking:** `treasury.add_signer` now requires `signer_type` and `signer_id`,
  and `treasury.remove_signer` takes the signer's UUID, not its address.
- `sharing.access` with a passphrase now sends a `POST`. It sent the passphrase in
  the body of a `GET`, where the API does not read it.
- `approvals.get(wait=)` and `get_status(wait=)` add the wait to the client's
  timeout, so a 30 s long-poll no longer times out on the default 30 s.
- `discovery.directory(page_size=)` sends `per_page`, the name the API reads.
- `memory` percent-encodes namespaces and keys, so `?`, `#` and `/` stay part of the
  name. `.` and `..` raise `ValueError`.
- Secret paths are percent-encoded, so `?`, `#` and `%` stay part of the name
  where they used to change which secret was addressed. A path with a `.` or `..`
  segment raises `ValueError`.
- `env_vars` keys and environment slugs, and the namespaces and keys of platform
  connection memory, are encoded the same way. A `/` in one of these is encoded too,
  and a name that is `.` or `..` raises `ValueError`.

## 0.61.16

Signed approval receipts.

- `approvals.request(..., challenge=)`: optional base64url, up to 64 bytes
  decoded, copied unchanged into the signed receipt.
- `approvals.get_status(id, wait=)`: the agent status poll, now with
  `risk_tier`, `decided_by`, `decided_at`, `auth_method` and the signed
  `receipt` once approved or rejected. `wait` (max 30 s) long-polls.
- `approvals.get(id, wait=)` long-polls the same way.

## 0.61.15

Connection runtime lifecycle, and two new runtime settings.

- `platform`: `start_connection_runtime`, `stop_connection_runtime`,
  `restart_connection_runtime`, `update_connection_runtime` (PATCH; name,
  `env_public`, `idle_timeout_secs`, `startup_command`, `expose_http`, `slug`,
  `inbound_auth`, `keep_warm`, `persistent_volume`), `get_connection_runtime_logs`
  (optional `tail`) and `delete_connection_runtime`. All use plt_ auth. Start
  answers 202 while the runtime is still starting.
- `platform.create_connection_runtime` takes keyword-only `keep_warm` and
  `persistent_volume`, merged into `body` (the caller's dict is not modified).
- `runtimes.create` and `runtimes.update` take `keep_warm` and `persistent_volume`.
  `keep_warm` keeps one instance alive while the runtime is running.
  `persistent_volume` mounts `/data`, which survives restarts, redeploys and image
  updates (paid plans). Both need a preset with at least 1 vCPU, and changes take
  effect at the next start.

## 0.61.14

Route fixes. Each of these called a path the API does not serve and got a 404.

- `audit.list` calls `GET /v1/audit/events` (was `/v1/audit`). Adds `from_time` / `to_time`.
  `resource_type` is still accepted but not sent; the API has no such filter.
- `sharing`:
  - `create(secret_id, *, recipient_type, expires_at, ...)` posts to
    `/v1/secrets/{secret_id}/share` with the body the API expects (`recipient_type`,
    `expires_at`, optional `recipient_id`, `email`, `permissions`, `max_access_count`,
    `passphrase`, `ip_allowlist`). The old `vault_id` / `secret_path` / `expires_in_hours`
    arguments are gone; that call never worked.
  - `list_outbound` calls `/v1/shares/outbound`.
  - `revoke` (and its alias `delete`) calls `DELETE /v1/share/{share_id}`.
  - `access` calls `GET /v1/share/{share_id}`, passphrase in the body, and sends the
    client's token when it has one (needed for user/agent-targeted shares).
  - `get` removed: the API has no single-share read for the creator.
- `org.update_setting` sends `PATCH /v1/org/settings` with `{key, value}` (was
  `PUT /v1/org/settings/{key}`). Optional `approval_id`.
- `channels.get` lists the agent's channels and returns the matching one; the API has no
  single-channel GET.
