"""token_intelligence + wallet_funding over a mocked HTTP transport (#1749).

Bodies are shaped after the live keyed OpenAPI (2026-12-04):
GET /rhc/tokens/{address}/intelligence and GET /rhc/wallet/{address}/funding.
No network, no credentials.
"""
import asyncio

import httpx
import pytest

from robinhood_chain import KeylessNotAvailableError, PaymentPolicy, RobinhoodClient, TierError
from robinhood_chain.types import TOKEN_INTELLIGENCE_MODULES, TOKEN_INTELLIGENCE_STATUSES

TOKEN = "0x" + "ab" * 20
WALLET = "0x" + "cd" * 20
FUNDER = "0x" + "ef" * 20


@pytest.fixture
def transport(monkeypatch):
    calls = []
    state = {"handle": lambda request: httpx.Response(200, json={})}

    def handle(request):
        calls.append(request)
        return state["handle"](request)

    original_async = httpx.AsyncClient
    mock = httpx.MockTransport(handle)
    with httpx.Client(transport=mock) as sync:
        monkeypatch.setattr(httpx, "get", sync.get)
        monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: original_async(transport=mock, **kw))
        monkeypatch.setattr("robinhood_chain.client.time.sleep", lambda _s: None)
        yield state, calls


def _module(status, reason=None, data=None, **extra):
    m = {
        "status": status, "reason": reason, "as_of": "2026-12-04T09:59:58Z" if status == "ready" else None,
        "provenance": {"source": "/api/v1/rhc/tokens/{address}", "chain": "robinhood-chain", "upstream_status": 200, "cache": "miss"},
        "coverage": {"kind": "point_in_time", "historical_completeness": None},
        "limitations": [],
    }
    if data is not None:
        m["data"] = data
    m.update(extra)
    return m


INTELLIGENCE = {
    "contract_version": 1, "chain": "robinhood-chain", "chain_id": 4663, "address": TOKEN,
    "address_format": "evm_hex", "native_asset": "ETH", "requested": ["snapshot", "holder_count", "flow"],
    "generated_at": "2026-12-04T10:00:00Z",
    "budget": {"cost_used": 6, "cost_limit": 8, "max_modules": 5, "source_reads": 3,
               "module_timeout_ms": 2500, "request_deadline_ms": 2700, "concurrency": 5},
    "summary": {"ready": 1, "unverified": 1, "timeout": 1},
    "modules": {
        "snapshot": _module("ready", data={"token_address": TOKEN}),
        "holder_count": _module("unverified", "stale_measurement", data={"holder_count": 412}, stale={
            "served_from": "persisted_measurement", "measured_at": "2026-12-04T09:00:00Z",
            "measured_at_basis": "source_as_of", "age_seconds": 3600, "source": "rhc_holder_live_counts.updated_at",
            "refreshing": True, "refresh_reason": "module_timeout", "previous_status": None, "previous_reason": None}),
        "flow": _module("timeout", "module_timeout"),
    },
}


@pytest.mark.parametrize("use_async", [False, True], ids=["sync", "async"])
def test_token_intelligence_route_include_and_statuses(transport, use_async):
    state, calls = transport
    state["handle"] = lambda request: httpx.Response(200, json=INTELLIGENCE)
    c = RobinhoodClient(api_key="msk_fixture")
    target = c.aclient() if use_async else c
    r = target.token_intelligence(TOKEN, include=["snapshot", "holder_count", "flow"])
    r = asyncio.run(r) if use_async else r
    assert len(calls) == 1
    req = calls[0]
    assert req.method == "GET"
    assert req.url.path == f"/api/v1/rhc/tokens/{TOKEN}/intelligence"
    assert req.url.params["include"] == "snapshot,holder_count,flow"
    assert req.headers["authorization"] == "Bearer msk_fixture"
    assert r["chain_id"] == 4663
    assert r["modules"]["snapshot"]["status"] == "ready"
    assert r["modules"]["holder_count"]["stale"]["served_from"] == "persisted_measurement"
    # A timed-out module carries no data: never a zero.
    assert "data" not in r["modules"]["flow"]
    assert set(r["modules"]) <= set(TOKEN_INTELLIGENCE_MODULES)
    assert all(m["status"] in TOKEN_INTELLIGENCE_STATUSES for m in r["modules"].values())


def test_token_intelligence_string_include_and_budget_error(transport):
    state, calls = transport
    state["handle"] = lambda request: httpx.Response(400, json={"error": "include_budget_exceeded"})
    c = RobinhoodClient(api_key="msk_fixture")
    with pytest.raises(Exception) as caught:
        c.token_intelligence(TOKEN, include="snapshot,risk,holders,flow")
    assert getattr(caught.value, "status_code", getattr(caught.value, "status", None)) == 400
    assert calls[0].url.params["include"] == "snapshot,risk,holders,flow"


def test_token_intelligence_below_pro_is_a_tier_error(transport):
    state, _calls = transport
    state["handle"] = lambda request: httpx.Response(403, json={"error": "PRO tier required"})
    with pytest.raises(TierError):
        RobinhoodClient(api_key="msk_fixture").token_intelligence(TOKEN, include=["snapshot"])


TRANSFER = {
    "asset": "native", "symbol": "ETH", "decimals": 18,
    "amount_raw": "123456789012345678901234567890", "amount": "123456789012.34567890123456789",
    "transfer_count": 2, "first_seen": "2026-09-21T10:00:00Z", "last_seen": "2026-09-22T10:00:00Z",
    "transactions": [{"tx": "0x" + "ee" * 32, "explorer_url": "https://explorer.invalid/tx"}],
}
FACT = {
    "source_address": FUNDER, "asset": {"funding_type": "native", "asset": "native", "symbol": "ETH", "decimals": 18},
    "amount_raw": "123456789012345678901234567890", "amount": None, "funded_at": "2026-09-21T10:00:00Z",
    "last_funded_at": "2026-09-22T10:00:00Z", "transfer_count": 2, "shared_infrastructure": False,
}


def _funding(view):
    fact = dict(FACT)
    if view == "ULTRA":
        fact["relationships"] = {"status": "ok", "same_source_wallet_count": 7,
                                 "same_source_deployer_count": None, "counts_capped": False, "note": "n"}
    return {
        "chain": "robinhood", "chain_id": "eip155:4663", "native_asset": "ETH", "address": WALLET,
        "status": "ok", "summary": "s",
        "shared_funders": [{"funder": FUNDER, "funder_explorer_url": "u", "funder_label": None, "service_funder": False,
                            "to_this_wallet": [TRANSFER],
                            "connected_wallets": [{"address": "0x" + "12" * 20, "explorer_url": "u",
                                                   "tracked_as": ["kol"], "transfers": [TRANSFER]}]}],
        "pagination": {"limit": 5, "offset": 0, "total": 1, "has_more": False},
        "coverage": {"collection_enabled": True, "mode": "on", "stale": False},
        "disclaimer": "Evidence of a funding connection, not proof of common ownership.",
        "direct_funding": {"observed": True, "coverage": "forward_only", "coverage_explanation": "x",
                           "observation_started_at": "2026-09-20T13:11:51Z", "native_funding": fact,
                           "token_funding": {"observed": False, "reason": "none_observed", "explanation": "y"},
                           "sources": [fact], "source_count": 1, "read_status": "ok"},
        "wallet_coverage": {"state": "tracked", "currently_tracked": True, "ever_tracked": True,
                            "address_kind": "eoa", "limitations": ["internal_eth_transfers_not_visible"]},
    }


@pytest.mark.parametrize("use_async", [False, True], ids=["sync", "async"])
@pytest.mark.parametrize("view", ["PRO", "ULTRA"])
def test_wallet_funding_route_params_exact_amounts_and_tiering(transport, use_async, view):
    state, calls = transport
    state["handle"] = lambda request: httpx.Response(200, json=_funding(view))
    c = RobinhoodClient(api_key="msk_fixture")
    target = c.aclient() if use_async else c
    r = target.wallet_funding(WALLET, limit=5, offset=0)
    r = asyncio.run(r) if use_async else r
    req = calls[0]
    assert req.method == "GET"
    assert req.url.path == f"/api/v1/rhc/wallet/{WALLET}/funding"
    assert req.url.params["limit"] == "5" and req.url.params["offset"] == "0"
    assert r["status"] == "ok"
    # uint256 amounts stay exact strings.
    assert r["shared_funders"][0]["to_this_wallet"][0]["amount_raw"] == "123456789012345678901234567890"
    native = r["direct_funding"]["native_funding"]
    if view == "PRO":
        assert "relationships" not in native  # ULTRA+ only
    else:
        assert native["relationships"]["same_source_wallet_count"] == 7
        assert native["relationships"]["same_source_deployer_count"] is None  # unknown, never 0
    assert r["wallet_coverage"]["state"] == "tracked"


def test_wallet_funding_defaults_send_no_paging_params(transport):
    state, calls = transport
    state["handle"] = lambda request: httpx.Response(200, json=_funding("PRO"))
    RobinhoodClient(api_key="msk_fixture").wallet_funding(WALLET)
    assert "limit" not in calls[0].url.params and "offset" not in calls[0].url.params


def test_both_are_key_mode_only():
    c = RobinhoodClient(private_key="0x" + "11" * 32, payment_policy=PaymentPolicy(
        pay_to="0x" + "22" * 20, max_amount_atomic=40000, max_total_amount_atomic=80000))
    with pytest.raises(KeylessNotAvailableError):
        c.token_intelligence(TOKEN, include=["snapshot"])
    with pytest.raises(KeylessNotAvailableError):
        c.wallet_funding(WALLET)
