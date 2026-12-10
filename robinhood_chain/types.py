"""Typed response shapes for the Robinhood Chain API (EVM-native, chain id 4663).

These mirror the fields documented in the Robinhood Chain OpenAPI spec. They are
``TypedDict``s with ``total=False`` — the API may omit nullable fields, and tiers
gate some fields (BASIC/PRO/ULTRA), so treat every key as optional at runtime.

All addresses are lowercase ``0x`` EVM strings. Amounts are ETH-denominated
(``eth_amount``, ``net_flow_eth``); on-chain references are ``tx_hash`` /
``block_number``. There are NO Solana field names here.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Union

try:  # TypedDict is in typing from 3.8, but Optional-key semantics are cleanest here
    from typing import TypedDict
except ImportError:  # pragma: no cover - py<3.8 not supported anyway
    from typing_extensions import TypedDict  # type: ignore


# ── shared ──


class RhcTokenRiskSummary(TypedDict, total=False):
    """Precomputed risk snapshot (same engine as ``/rhc/tokens/{address}/risk``).

    A ``None`` risk block means NOT ASSESSED, not safe. Always read ``checked_at``.
    """

    sellable: Optional[str]  # "yes" | "no" | "unknown"; "no" = router sell-simulation REVERTED
    upgradeable: Optional[bool]
    score: Optional[int]  # 0–100, conservative
    checked_at: str


class ScanMeta(TypedDict, total=False):
    """Present when a filter was applied after the candidate fetch (audit F09)."""

    post_filtered: bool
    scanned: int
    scan_truncated: bool  # True ⇒ the scan budget ran out; more matches MAY exist
    scan_budget: int


# ── /rhc/kol/feed ──


class KolScore(TypedDict, total=False):
    winrate_7d: Optional[float]  # 0–1, closed positions only
    winrate_30d: Optional[float]
    strategy: Optional[str]  # scalper | day_trader | swing | inactive | unscored
    closed_positions_30d: Optional[int]


class KolFeedFilteredBy(TypedDict, total=False):
    min_kol_winrate: Optional[float]
    strategy: Optional[str]


class KolFeedTrade(TypedDict, total=False):
    evm_address: str
    kol_name: Optional[str]
    kol_twitter: Optional[str]
    token_address: str
    token_symbol: Optional[str]
    token_name: Optional[str]
    launchpad: Optional[str]
    is_graduated: Optional[bool]
    deployer_tier: Optional[str]
    token_age_minutes: Optional[int]
    action: str
    eth_amount: Optional[float]
    token_amount: Optional[float]
    price_usd_at_trade: Optional[float]
    market_cap_usd_at_trade: Optional[float]
    current_mc_usd: Optional[float]
    peak_mc_usd: Optional[float]
    liquidity_usd: Optional[float]
    liquidity_basis: str  # "v4_virtual_ceiling" | "measured"
    risk: Optional[RhcTokenRiskSummary]  # None = not assessed (NOT safe)
    mc_multiple_since_trade: Optional[float]
    dex: str
    pool: Optional[str]
    tx_hash: str
    block_number: int
    traded_at: str
    kol_score: Optional[KolScore]  # None = no score row yet, never "not looked up"


class KolFeedResponse(TypedDict, total=False):
    chain: str
    trades: List[KolFeedTrade]
    count: int
    filtered_by: KolFeedFilteredBy  # echo of the KOL-score filters (None = not applied)
    matched_kols: Optional[int]  # None when neither min_kol_winrate nor strategy is set
    data_age_seconds: Optional[int]
    next_before: Optional[str]
    next_cursor: Optional[str]  # pass as ``cursor`` for the next (older) page; None at the end
    has_more: bool  # False only when the feed is exhausted
    scan: ScanMeta


# ── /rhc/kol/leaderboard ──


class KolLeaderboardRow(TypedDict, total=False):
    kol_name: Optional[str]
    kol_twitter: Optional[str]
    trades: int
    buys: int
    sells: int
    buy_eth: float
    sell_eth: float
    net_eth: float
    tokens_traded: int
    last_trade_at: str
    # Win-rate sorts only (sort="winrate_7d" | "winrate_30d", PRO+); the activity
    # fields above are then absent. Same numbers as kol_wallet(include_performance=True).
    evm_address: str
    status: str
    winrate_7d: Optional[float]
    winrate_30d: Optional[float]
    closed_positions_7d: int
    closed_positions_30d: int
    pnl_7d_eth: Optional[float]
    pnl_30d_eth: Optional[float]
    median_hold_minutes_30d: Optional[float]
    auto_strategy_tag: Optional[str]
    data_fingerprint: Optional[str]
    computed_at: str


class KolLeaderboardResponse(TypedDict, total=False):
    chain: str
    period: str
    leaderboard: List[KolLeaderboardRow]
    count: int
    sort: str
    min_closed: int
    scores_meta: dict


# ── /rhc/kol/hot-tokens ──


class HotToken(TypedDict, total=False):
    token_address: str
    token_symbol: Optional[str]
    token_name: Optional[str]
    launchpad: Optional[str]
    is_graduated: Optional[bool]
    deployer_tier: Optional[str]
    kols_buying: int
    buys: int
    sells: int
    buy_eth: float
    net_eth: float
    market_cap_usd: Optional[float]
    last_trade_at: str


class HotTokensScan(TypedDict, total=False):
    complete: bool
    truncated: bool
    rows_scanned: int
    row_cap: int
    oldest_scanned_at: Optional[str]
    window_start: str
    limitation: Optional[str]


class HotTokensResponse(TypedDict, total=False):
    chain: str
    window: str
    tokens: List[HotToken]
    count: int
    scan: HotTokensScan


# ── /rhc/kol/{wallet} ──


class KolProfileStats(TypedDict, total=False):
    trades: int
    buys: int
    sells: int
    buy_eth: float
    sell_eth: float
    net_eth: float
    tokens_traded: int
    window: str


class KolPerformance(TypedDict, total=False):
    """``include_performance=True`` (PRO+): 7d/30d win rate (percent of fully closed
    positions), realized PnL and strategy from the FIFO wallet snapshot. Empty
    windows are ``None``, never 0."""
    status: str  # available | partial | unavailable
    reason: Optional[str]
    winrate_7d: Optional[float]
    winrate_30d: Optional[float]
    closed_positions_7d: int
    closed_positions_30d: int
    pnl_7d_eth: Optional[float]
    pnl_30d_eth: Optional[float]
    windows: dict
    median_hold_minutes_30d: Optional[float]
    auto_strategy_tag: Optional[str]  # scalper | day_trader | swing_trader | hodler
    strategy_reason: Optional[str]
    window_days: int
    definition: str
    notes: dict


class KolProfileResponse(TypedDict, total=False):
    chain: str
    evm_address: str
    kol_name: Optional[str]
    kol_twitter: Optional[str]
    stats: KolProfileStats
    trades: List[dict]
    performance: KolPerformance


# ── /rhc/trades ──


class DexTrade(TypedDict, total=False):
    block_number: int
    block_time: str
    tx_hash: str
    log_index: int
    dex: str
    pool: str
    trader: Optional[str]
    trader_eoa: Optional[str]  # effective trading account: tx.from, or the ERC-4337 userOp sender when bundled
    router: Optional[str]
    token_address: Optional[str]
    pair_status: str  # 2026-10: attributed | quote_quote | equity_equity | unsupported_pair; present only when recorded
    action: Optional[str]
    eth_amount: Optional[float]
    price_native: Optional[float]
    token_amount: Optional[float]  # 2026-11-14: token_amount_raw / 10**token_decimals, else eth_amount / price_native, else None
    token_amount_raw: Optional[str]  # exact raw integer of the token leg (uint256 decimal string)
    token_decimals: Optional[int]
    quote: Optional[Dict[str, Any]]  # the other side of this pool swap: {address, symbol, decimals}
    quote_amount_raw: Optional[str]
    quote_decimals: Optional[int]
    price_usd: Optional[float]
    mc_usd_at_trade: Optional[float]
    gas_price: Optional[float]
    tx_index: Optional[int]
    method_selector: Optional[str]
    liquidity: Optional[Union[float, str]]  # raw uint128; exact decimal str with exact_integers=True
    launchpad: Optional[str]
    is_kol: bool
    kol_name: Optional[str]
    deployer_tier: Optional[str]


class TradesResponse(TypedDict, total=False):
    chain: str
    trades: List[DexTrade]
    count: int
    has_more: bool
    next_before: Optional[str]  # opaque (block_time, id) cursor; None when has_more is False
    data_contract: DataContract  # server 2026-11 (rhc-trades.v1); absent on older servers
    exact_integers: "ExactIntegersMarker"  # only with exact_integers=True


# ── /rhc/lp-events ──


class LpEvent(TypedDict, total=False):
    """One liquidity event from ``GET /rhc/lp-events``.

    Without ``action`` every row is ``event == "remove"`` (the default feed is
    removals only); ``action="add"|"pool_created"|"all"`` opts into adds (kept
    7 days) and pool creations (2026-09-23). Amounts are raw on-chain uint256
    integers as decimal **strings**; v4 rows carry ``liquidity`` only (the pool
    manager emits no token amounts), so ``amount0`` / ``amount1`` /
    ``token_amount_raw`` are ``None`` there.
    """

    event: str  # "remove" (default) | "add" | "pool_created"
    pool: str
    dex: str  # uniswap-v2 | uniswap-v3 | uniswap-v4
    fee_tier: Optional[int]
    token_address: str
    token_symbol: Optional[str]
    token_name: Optional[str]
    token_decimals: Optional[int]
    launchpad: Optional[str]
    provider: Optional[str]  # wallet that removed liquidity
    provider_is_token_deployer: bool  # the classic rug shape
    provider_deployer_tier: Optional[str]
    provider_kol_name: Optional[str]
    liquidity: Optional[str]  # raw liquidity units removed (v3/v4), uint256 as str
    amount0: Optional[str]  # raw token0 amount (v2/v3 only), uint256 as str
    amount1: Optional[str]  # raw token1 amount (v2/v3 only), uint256 as str
    token0: Optional[str]
    token1: Optional[str]
    token_amount_raw: Optional[str]  # amount0 or amount1, whichever is the token side
    quote_token: Optional[str]
    quote_amount_raw: Optional[str]
    block_number: int
    block_time: str  # exact block header timestamp (ISO 8601)
    tx_hash: str
    log_index: int
    # Depth fields (2026-09-23) — None where the pool state was unknown and on older rows.
    tick_lower: Optional[int]  # v3/v4 position range; None on v2 (full range)
    tick_upper: Optional[int]
    liquidity_delta: Optional[str]  # signed, int256 as str
    in_range: Optional[bool]  # tick_lower <= tick < tick_upper just before the event
    active_liquidity_delta: Optional[str]  # liquidity_delta in range, "0" out of range
    active_share: Optional[float]  # |active delta| / active L before (v3/v4); adds can exceed 1
    active_share_reason: Optional[str]  # why active_share is None (rhc/054): pool_created | not_concentrated | pool_state_unknown | active_liquidity_unknown | no_active_liquidity
    share_of_reserves: Optional[float]  # v2 only, from the pair's Sync
    material: Optional[bool]  # a removal of >= 25 % of reserves / active liquidity


class LpEventsCoverage(TypedDict, total=False):
    """Honesty block on ``LpEventsResponse``: ``events`` = the actions this
    response covers (``["remove"]`` by default), ``adds_persisted``,
    ``adds_retention_days``."""

    events: List[str]
    adds_persisted: Optional[bool]  # None when the probe failed
    adds_retention_days: int
    note: str
    since: str


class LpEventsResponse(TypedDict, total=False):
    chain: str
    events: List[LpEvent]
    count: int
    has_more: bool
    next_before: Optional[str]  # opaque cursor — pass back as before=
    coverage: LpEventsCoverage


# ── WS rhc:lp_events / rhc:token_locks lifecycle (2026-09-23) ──


class RhcLpStreamEvent(TypedDict, total=False):
    """``rhc:lp_event`` frame data (channel ``rhc:lp_events``, ULTRA+).

    Frame id ``rhc:lp_event:<tx_hash>:<log_index>``. Every key is present
    (None when unknown). ``in_range`` / ``active_*`` are None with
    ``active_share_reason == "pool_state_unknown"`` when the pool's tick was
    not known — never guessed. ``amount0`` / ``amount1`` are None on v4.
    ``provider`` is usually a router / position manager, not the beneficial
    owner. No USD field.
    """

    chain: str
    action: str  # add | remove | pool_created
    dex: str  # uniswap-v2 | uniswap-v3 | uniswap-v4
    pool: str  # address (v2/v3) or bytes32 poolId (v4)
    token_address: Optional[str]
    token: Dict[str, Any]  # {address, symbol (<= 32 code points), decimals}
    token0: Optional[str]
    token1: Optional[str]
    provider: Optional[str]
    liquidity: Optional[str]
    amount0: Optional[str]
    amount1: Optional[str]
    tick_lower: Optional[int]
    tick_upper: Optional[int]
    liquidity_delta: Optional[str]
    in_range: Optional[bool]
    active_liquidity_delta: Optional[str]
    active_share: Optional[float]
    active_share_reason: Optional[str]  # pool_created | not_concentrated | pool_state_unknown | active_liquidity_unknown | no_active_liquidity
    share_of_reserves: Optional[float]
    material: Optional[bool]  # removal >= 25 %; None for adds / creations / unknown shares
    block_number: Optional[int]
    block_time: Optional[str]
    tx_hash: str
    log_index: Optional[int]


class RhcTokenUnlockScheduleEvent(TypedDict, total=False):
    """``rhc:token_unlock_upcoming`` (an unlock within 24 h) /
    ``rhc:token_unlock_available`` (passed within 30 min — claimable per the
    schedule, NOT claimed) on ``rhc:token_locks`` with
    ``filters={"lifecycle": True}``. Frame id ``<event>:<event_key>``."""

    event_key: str  # <lock_id>:<type>:<unlock epoch s>
    lock_id: str
    token_address: str
    family: str
    observed_at: Optional[str]
    unlock_at: str
    unlock_kind: str  # cliff | final | tranche
    amount_raw: Optional[str]
    amount_reason: Optional[str]  # e.g. position_nft_no_token_amount
    unlocked_total_raw: Optional[str]
    release_model: str  # at_end | linear | tranched
    claimable: bool  # only on rhc:token_unlock_available
    chain: str
    locker: Optional[str]
    kind: Optional[str]
    subject: Optional[str]
    lp_kind: Optional[str]
    lp_pool: Optional[str]
    sender: Optional[str]
    recipient: Optional[str]
    locked_amount_raw: Optional[str]
    amount_unit: Optional[str]
    decimals: Optional[int]  # None for LP locks
    withdrawals_tracked: bool  # always False on RHC


# ── WS Phase 4 (2026-09-23): rhc:token_candles, rhc:token_risk, rhc:wallet_scores ──
# Filters: rhc:token_candles {"addresses": [...] (REQUIRED, per-connection cap
# PRO 25 / ULTRA 100 / BUSINESS 250), "updates": bool}; rhc:token_risk
# {"addresses": [...] (REQUIRED, same caps), "risk_events":
# ["rhc:risk_verdict_changed"], "risk_snapshot": bool (default True)};
# rhc:wallet_scores {"wallets": [...] (REQUIRED, 0x deployers; may mix base58
# when the subscription also holds wallet:scores), "score_events": [...]}.


class RhcCandleClosedEvent(TypedDict, total=False):
    """``rhc:candle_closed`` / ``rhc:candle_revised`` on ``rhc:token_candles`` —
    the STORED rhc_ohlc_1m row, identical live and on a durable resume. Frame
    id ``candle:robinhood:<address>:<bucket_start epoch s>`` (+ ``:r<n>`` for
    the n-th revision). ``revision`` 0 = the close; a rewrite bumps it and is
    announced as ``rhc:candle_revised`` with the full row."""

    chain: str  # "robinhood"
    address: str
    bucket_start: str
    bucket_end: str  # bucket_start + 60 s
    closed_at: Optional[str]
    revision: int
    revised_at: Optional[str]  # None for revision 0
    open_price_usd: Optional[float]
    high_price_usd: Optional[float]
    low_price_usd: Optional[float]
    close_price_usd: Optional[float]
    open_mc_usd: Optional[float]
    high_mc_usd: Optional[float]
    low_mc_usd: Optional[float]
    close_mc_usd: Optional[float]
    close_liquidity_usd: Optional[float]
    close_supply: Optional[float]
    volume_usd: Optional[float]
    buy_volume_usd: Optional[float]
    sell_volume_usd: Optional[float]
    trades: Optional[int]
    buy_count: Optional[int]
    sell_count: Optional[int]
    dex: Optional[str]
    pool_address: Optional[str]
    final: bool  # always True
    source: str  # "rhc_ohlc_1m"


class RhcCandleUpdateEvent(TypedDict, total=False):
    """``rhc:candle_update`` (``filters={"updates": True}``) — the in-progress
    minute, <= 1 per address per second. State stream: no id/seq, never
    replayed, no snapshot on subscribe."""

    chain: str
    address: str
    bucket_start: str
    bucket_end: str
    open_price_usd: Optional[float]
    high_price_usd: Optional[float]
    low_price_usd: Optional[float]
    close_price_usd: Optional[float]
    close_mc_usd: Optional[float]
    volume_usd: Optional[float]
    trades: Optional[int]
    final: bool  # always False
    as_of: Optional[str]
    source: str  # "rhc-dex-stream:open_candle"


class RhcRiskVerdict(TypedDict, total=False):
    """A stored RHC risk verdict (event before/after, snapshot verdict).
    ``score`` = 100 - penalties: HIGHER = SAFER, the opposite of Solana's
    risk_score; never compare the two."""

    score: Optional[int]
    sellable: Optional[bool]
    sellable_reason: Optional[str]
    proxy_kind: Optional[str]
    upgradeable: Optional[bool]
    owner_model: Optional[str]
    can_mint: Optional[bool]
    can_pause: Optional[bool]
    lp_custody: Optional[str]
    lp_burned_pct: Optional[float]
    code_size: Optional[int]
    flags: List[str]


class RhcRiskVerdictChangedEvent(TypedDict, total=False):
    """``rhc:risk_verdict_changed`` on ``rhc:token_risk`` — a sweep recheck
    stored a different verdict. The change happened somewhere in
    (previous_checked_at, checked_at], never at checked_at. A first
    assessment is never an event."""

    chain: str
    token_address: str
    event_key: str  # <token>:verdict:<checked_at epoch ms>
    changed: List[str]  # subset of score, sellable, proxy_kind, upgradeable, owner_model, can_mint, can_pause, lp_custody, flags
    flags_added: List[str]
    flags_removed: List[str]
    before: RhcRiskVerdict
    after: RhcRiskVerdict
    checked_at: str
    previous_checked_at: Optional[str]
    score_semantics: str  # "higher_is_safer"
    detection: Dict[str, Any]  # {method: "recheck_sweep", recheck_target_hours, sweep_interval_minutes, min_liquidity_usd, note}
    written_at: str
    source: str  # "rhc_token_risk"


class RhcRiskVerdictSnapshot(TypedDict, total=False):
    """``rhc:risk_verdict`` snapshot frame (snapshot=True, no id/seq) — the
    current stored verdict of one scoped address."""

    chain: str
    token_address: str
    assessed: bool
    verdict: Optional[RhcRiskVerdict]
    checked_at: Optional[str]
    score_semantics: str  # "higher_is_safer"
    source: str  # "rhc_token_risk"


class RhcDevActivityProvenance(TypedDict, total=False):
    source: str  # "rhc_dex_stream"
    decoder: str  # "rhc-swap"
    map_source: str  # "launchpad" | "pool_creator"
    attribution: str  # "creator" | "pool_creator" (weaker: only the first pool's creator is known)
    map_age_ms: Optional[int]
    mode: str  # "on"
    late_classified: bool


class RhcDevActivityEvent(TypedDict, total=False):
    """``rhc:dev_activity`` (WS ULTRA+, webhook PRO+) — the token's RECORDED
    developer buying or selling its own token. Same contract as Solana
    ``dev:activity`` with chain "robinhood": signature = tx hash, slot = block
    number, block_time = chain time, quote_amount = the ETH value of the leg.

    NO-TRANSFER BOUNDARY (v1): only ``dev_buy`` / ``dev_sell`` are delivered.
    A developer token transfer is never on this channel and a missing event is
    not evidence that no transfer happened. Dedupe on ``id``."""

    id: str
    v: int
    type: str  # "dev_buy" | "dev_sell"
    chain: str  # "robinhood"
    mint: str
    deployer_wallet: str
    actor_wallet: str
    actor_role: str  # "deployer"
    action: str  # "buy" | "sell"
    signature: str
    slot: Optional[int]
    block_time: Optional[str]
    observed_at: Optional[str]
    region: None
    token_amount_raw: Optional[str]
    token_decimals: Optional[int]
    token_amount: Optional[float]
    quote_amount: Optional[float]
    quote_mint: Optional[str]
    venue: Optional[str]
    counterparty_wallet: None
    counterparty_class: None
    supply_pct: Optional[float]
    identity_evidence: bool
    catchup_replay: bool
    provenance: RhcDevActivityProvenance


class RhcDeployerTierChangedEvent(TypedDict, total=False):
    """``rhc:deployer_tier_changed`` on ``rhc:wallet_scores`` — the 5-min
    mv_rhc_deployers refresh found a different tier ("recomputed at T").
    Entering a ranked tier has tier_before "neutral"; a first appearance
    already ranked has tier_before None + first_appearance True; leaving the
    matview has tier_after None."""

    event_key: str  # <address>:<refresh epoch ms>
    chain: str
    address: str
    tier_before: Optional[str]  # elite | good | spammer | neutral
    tier_after: Optional[str]
    first_appearance: bool
    stats: Optional[Dict[str, Any]]  # tokens_deployed, graduated, graduation_rate, runners, runner_rate, best_peak_mc_usd, first_deploy_at, last_deploy_at
    computed_at: str
    source: str  # "matview_refresh" (v1 and v2: recomputed at T by a periodic refresh)
    matview: str  # "mv_rhc_deployers" (where stats comes from)
    # Deployer Hunter v2 events only (after the cutover); stats above is then DEPRECATED (v1 values):
    rule_version: str  # "v2.0"
    tier_source: str  # "rhc_deployer_reputation_v2"
    stats_v2: Optional[Dict[str, Any]]  # tokens_deployed, resolved_launches, organic_runners, lifetime_rate, recent_rate, manipulation_status, first_deploy_at


# ── /rhc/tokens ──


class TokenRow(TypedDict, total=False):
    token_address: str
    symbol: Optional[str]
    name: Optional[str]
    decimals: Optional[int]
    asset_class: Optional[str]  # "equity" (beacon-verified tokenized stock/ETF) or None
    first_seen_at: Optional[str]  # when our node first saw it trade / get a pool
    launchpad: Optional[str]
    is_graduated: Optional[bool]
    deployer_address: Optional[str]
    deployer_tier: Optional[str]
    price_usd: Optional[float]
    market_cap_usd: Optional[float]
    fdv_usd: Optional[float]
    peak_mc_usd: Optional[float]
    peak_mc_at: Optional[str]
    drawdown_from_peak_pct: Optional[int]
    liquidity_usd: Optional[float]
    liquidity_basis: str  # "v4_virtual_ceiling" | "measured"
    primary_dex: Optional[str]
    primary_pool: Optional[str]
    last_trade_time: Optional[str]


class TokensResponse(TypedDict, total=False):
    chain: str
    tokens: List[TokenRow]
    count: int
    sort: str
    scan: ScanMeta
    since: Optional[str]  # sort="newest" only — echoes the request's ``since``
    next_since: Optional[str]  # sort="newest" only — feed back as ``since``
    note: str  # sort="newest" / "oldest" only — first_seen_at + cursor semantics
    after: Optional[str]  # sort="oldest" only — echoes the request's ``after``
    cursor: Optional[str]  # sort="oldest" only — echoes the request's ``cursor``
    has_more: bool  # sort="oldest" only — False ONLY when the candidates ran out
    next_cursor: Optional[str]  # sort="oldest" only (preferred) — None = walk complete
    next_after: Optional[str]  # sort="oldest" only, legacy inclusive cursor


# ── /rhc/equities ──


class Equity(TypedDict, total=False):
    """One official Robinhood tokenized equity (stock or ETF).

    Identity is the issuer BEACON, never the name: a token is listed only if
    its contract is an EIP-1967 beacon proxy on Robinhood's issuer beacon
    (``issuer_beacon``), so the fake "GameStop • Robinhood Token" contracts
    never appear here.
    """

    token_address: str
    symbol: Optional[str]
    name: Optional[str]  # underlying name, "• Robinhood Token" suffix stripped (display only)
    onchain_name: Optional[str]
    asset_class: str  # "equity"
    verified: bool  # always True here — beacon-verified by construction
    issuer_beacon: Optional[str]
    decimals: Optional[int]
    listed_at: Optional[str]
    price_usd: Optional[float]
    price_native: Optional[float]
    market_cap_usd: Optional[float]
    fdv_usd: Optional[float]
    peak_mc_usd: Optional[float]
    liquidity_usd: Optional[float]
    liquidity_basis: Optional[str]
    primary_dex: Optional[str]
    primary_pool: Optional[str]
    last_trade_time: Optional[str]
    trades_24h: int
    volume_eth_24h: float
    buys_24h: int
    sells_24h: int
    buyers_24h: int
    sellers_24h: int


class EquitiesIdentity(TypedDict, total=False):
    method: str  # "beacon"
    issuer_beacon: str
    note: str


class EquitiesResponse(TypedDict, total=False):
    chain: str
    equities: List[Equity]
    count: int
    total_equities: int
    sort: str
    identity: EquitiesIdentity
    stats_window: str  # "24h"
    stats_as_of: str


# ── /rhc/tokens/{address} ──


class RhcDeployerReputationSummary(TypedDict, total=False):
    """Deployer Hunter v2 (2026-10-19) reputation summary: tiers are earned on
    organic durable runners over resolved launches, weighted to the last 10."""

    tier: Optional[str]  # elite | good | neutral | spammer (Deployer Hunter v2)
    rule_version: Optional[str]  # "v2.0" ("v1" only during an operator rollback)
    resolved_launches: Optional[int]
    organic_runners: Optional[int]
    recent_rate: Optional[float]  # organic runner rate over the last 10 resolved launches
    survival_1h_rate: Optional[float]
    survival_sample: Optional[int]
    manipulation_status: Optional[str]  # none | suspected | manipulated
    confidence: Optional[str]  # high | medium | low


class RhcTokenOutcome(TypedDict, total=False):
    """Deployer Hunter v2 per-launch outcome; None until the token is scored."""

    rule_version: Optional[str]
    launched_at: Optional[str]
    detected_at: Optional[str]
    detected_mc_usd: Optional[float]  # the only base a since-detected multiple may use
    detection_delay_s: Optional[int]  # contract creation -> detection
    resolved: Optional[bool]
    reached_100k: Optional[bool]
    durable_runner: Optional[bool]
    organic_runner: Optional[bool]
    independent_traders: Optional[int]
    survived_1h: Optional[bool]
    risk_status: Optional[str]  # safe | unsafe | unknown
    manipulation_flags: List[str]
    manipulation_confidence: Optional[float]
    confidence: Optional[str]


class TokenDeployer(TypedDict, total=False):
    """Returned whenever the token row names its creator. Reputation fields are
    None while ``history_status`` is "pending" (not in the reputation view yet)
    or "unavailable" (that lookup failed)."""

    identity_status: str  # "known"
    history_status: str  # "computed" | "pending" | "unavailable"
    address: str
    tier: Optional[str]
    tokens_deployed: Optional[int]
    graduation_rate: Optional[float]  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    runner_rate: Optional[float]  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    runners: Optional[int]  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    best_peak_mc_usd: Optional[float]  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    launchpads: Optional[List[str]]  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    rule_version: Optional[str]  # "v2.0" ("v1" only during an operator rollback)
    resolved_launches: Optional[int]
    organic_runners: Optional[int]
    recent_rate: Optional[float]  # organic runner rate over the last 10 resolved launches
    survival_1h_rate: Optional[float]
    survival_sample: Optional[int]
    manipulation_status: Optional[str]  # none | suspected | manipulated
    confidence: Optional[str]  # high | medium | low


class TokenKolParticipant(TypedDict, total=False):
    kol_id: str
    name: Optional[str]
    twitter_url: Optional[str]
    buys: int
    sells: int
    last_trade_at: Optional[str]


class TokenKolActivityWindow(TypedDict, total=False):
    kind: str  # "all_time" | "latest_trades"
    first_trade_at: Optional[str]
    last_trade_at: Optional[str]


class TokenKolActivity(TypedDict, total=False):
    distinct_kols: int  # distinct stable KOL ids, not display names
    names: List[str]
    buys: int
    sells: int
    net_eth: float
    distinct_wallets: int
    buy_eth: float
    sell_eth: float
    participants: List[TokenKolParticipant]  # up to 20, most recent first
    identity: str  # "kol_wallet_id"
    window: TokenKolActivityWindow
    basis: str  # "all_trades" (complete aggregate) or "latest_N_trades" (fallback sample)
    complete: bool
    sample_size: int  # fallback sample only


class TokenProjectMetadata(TypedDict, total=False):
    name: Optional[str]
    symbol: Optional[str]
    description: Optional[str]
    image_url: Optional[str]
    website: Optional[str]
    twitter: Optional[str]
    telegram: Optional[str]
    discord: Optional[str]
    github: Optional[str]
    created_on: Optional[str]
    source: Optional[str]
    observed_at: Optional[str]
    sources: Dict[str, Dict[str, str]]
    metadata: Optional[Dict[str, Any]]
    onchain_metadata: Optional[Dict[str, Any]]
    additional_documents: List[Dict[str, Any]]
    metadata_truncated: bool
    website_check: Dict[str, str]


class ExactIntegersMarker(TypedDict):
    """Present only with exact_integers=True (2026-12): fields served as exact decimal strings."""

    applied: bool
    fields: List[str]
    unavailable: int  # values served as None because no exact source exists


class TokenDetail(TypedDict, total=False):
    project: TokenProjectMetadata
    chain: str
    token_address: str
    symbol: Optional[str]
    name: Optional[str]
    decimals: Optional[int]
    launchpad: Optional[str]
    is_graduated: Optional[bool]
    graduated_pool: Optional[str]
    graduated_at: Optional[str]
    deployer_address: Optional[str]
    deployer_identity_status: str  # "known" | "unresolved" | "unavailable"
    first_seen_at: Optional[str]
    token_age_minutes: Optional[int]
    price_usd: Optional[float]
    price_native: Optional[float]
    price_observed_at: Optional[str]  # last trade that set the price — the age anchor
    price_age_seconds: Optional[int]
    price_is_stale: bool  # True when price_age_seconds > 900
    price_updated_at: Optional[str]  # row write time — NOT a price-age anchor
    market_cap_usd: Optional[float]
    fdv_usd: Optional[float]
    peak_mc_usd: Optional[float]
    peak_mc_at: Optional[str]
    drawdown_from_peak_pct: Optional[int]
    total_supply_raw: Optional[Union[str, int, float]]  # raw uint256: JSON number by default, exact decimal str with exact_integers=True
    liquidity_usd: Optional[float]
    liquidity_basis: str  # "v4_virtual_ceiling" | "measured"
    liquidity_note: str
    liquidity_source: str  # "pool_balances" | "v4_virtual_ceiling" | "bonding_curve_reserve" | "unknown_venue"
    liquidity_status: str  # "available" | "verified_zero" | "unavailable" (None liquidity never means zero)
    primary_dex: Optional[str]
    primary_pool: Optional[str]
    last_trade_time: Optional[str]
    deployer: Optional[TokenDeployer]
    deployer_other_tokens: List[str]
    kol_activity: TokenKolActivity
    pools: List[dict]  # reserve0/reserve1/sqrt_price_x96: exact decimal str with exact_integers=True
    exact_integers: ExactIntegersMarker  # only with exact_integers=True
    degraded_fields: List[str]  # blocks whose lookup failed — unknown, not empty


# ── /rhc/tokens/{address}/candles ──


class Candle(TypedDict, total=False):
    bucket_start: str
    open_price_usd: float
    high_price_usd: float
    low_price_usd: float
    close_price_usd: float
    open_mc_usd: Optional[float]
    high_mc_usd: Optional[float]
    low_mc_usd: Optional[float]
    close_mc_usd: Optional[float]
    close_liquidity_usd: Optional[float]
    close_supply: Optional[float]
    volume_usd: float
    volume_buy_usd: Optional[float]
    volume_sell_usd: Optional[float]
    trades: int
    buy_count: Optional[int]
    sell_count: Optional[int]
    dex: Optional[str]
    pool_address: Optional[str]


# Functional form: ``from`` is a Python keyword, so it cannot be a class-syntax key.
CandlesResponse = TypedDict(
    "CandlesResponse",
    {
        "chain": str,
        "token_address": str,
        "timeframe": str,
        "from": Optional[str],  # window actually served; None when the token has no candles
        "to": Optional[str],
        "candles": List[Candle],
        "count": int,
        "truncated": bool,  # True when the page budget ran out before limit/from was reached
        "covered_from": Optional[str],  # oldest instant actually searched
        "as_of": str,  # 2026-11-07: response assembly time
        "open_bucket_start": str,  # 2026-11-07: still-open bucket start; candles at or after it will change
        "gap_fill": str,  # 2026-11-07: "none" = stored candles only, never synthesized; trades can be 0
    },
    total=False,
)


# ── /rhc/tokens/{address}/kol-consensus ──


class KolConsensus(TypedDict, total=False):
    total_kol_buyers: int
    total_kol_sellers: int
    kol_exit_rate: float
    net_flow_eth: float
    total_buy_eth: float
    total_sell_eth: float
    first_kol_buy_at: Optional[str]
    last_kol_buy_at: Optional[str]
    first_touch_wallet: Optional[str]
    first_touch_at: Optional[str]
    median_entry_mc_usd: Optional[float]
    entry_mc_samples: int
    total_trades: int
    buyers: List[str]
    exited: List[str]


class KolConsensusResponse(TypedDict, total=False):
    chain: str
    token_address: str
    current_mc_usd: Optional[float]
    current_price_usd: Optional[float]
    consensus: Optional[KolConsensus]


# ── /rhc/tokens/{address}/buyer-quality ──


class BuyerQualityBreakdown(TypedDict, total=False):
    early_buyers_analyzed: int
    alpha_wallet_count: int
    kol_count: int
    bundle_buyer_count: int
    dump_cluster_count: int
    recycled_early_buyer_count: int
    avg_historical_win_rate: Optional[float]
    bot_dominated: bool  # >50 % of the first 20 distinct buyers carry likely_bot; later wash/volume bots and fresh-wallet bots are not detected
    wallets_with_history: int  # buyers with ≥3 tokens of history
    qualified_win_rate_wallets: int  # buyers whose win rate fed the score


class BuyerQuality(TypedDict, total=False):
    score: int
    confidence: str
    signal: str
    breakdown: BuyerQualityBreakdown


class BuyerQualityResponse(TypedDict, total=False):
    chain: str
    token_address: str
    current_mc_usd: Optional[float]
    cohort_selection: str  # "distinct_first_buy" | "legacy_row_window"
    quality: BuyerQuality
    coverage: dict
    dump_cluster_held_now: dict  # include_balances only (PRO+): dump-cluster members' current balanceOf
    note: str


# ── /rhc/tokens/{address}/bundle ──


class BundleSummary(TypedDict, total=False):
    wallet_count: int
    bundle_kind: str  # "same_block" | "none"
    held_ratio: Optional[float]
    held_pct_of_supply: Optional[float]
    fully_exited: bool
    buy_volume: float
    tokens_held: float
    # 2026-10 (COV-23): "swap_only" | "swap_and_transfers"; swap_only = token
    # transfers are not applied (a member that transferred out still reads as holding).
    holdings_basis: str


class BundleWallet(TypedDict, total=False):
    rank: int
    wallet: str
    held_ratio: Optional[float]
    has_sold: bool
    is_kol: bool
    win_rate: Optional[float]
    likely_bot: bool
    tokens_held: float
    balance_now: Optional[dict]  # include_balances only: current balanceOf from our node; unverified != zero


class BundleResponse(TypedDict, total=False):
    chain: str
    token_address: str
    bundle: BundleSummary
    held_now: dict  # include_balances only (PRO+): totals only when every cohort wallet was read
    wallets: List[BundleWallet]


# ── /rhc/tokens/{address}/holders ──


class HolderGrowthWindow(TypedDict, total=False):
    """One holder-growth window (``1h`` / ``24h`` / ``7d``) on ``holder_growth``.

    Every count is ``None`` when the window could not be resolved (the chain had
    no ingested trades in it). Pools and burn addresses are excluded from all
    counts.
    """

    cutoff_block: Optional[int]  # lowest block at-or-after now()-window (~10 blocks/s)
    entered: Optional[int]  # first Transfer of this token at-or-after cutoff_block (any balance)
    entered_still_holding: Optional[int]  # entered ∩ balance > 0
    exited: Optional[int]  # pre-existing holders whose last Transfer in the window left them at 0
    net: Optional[int]  # entered_still_holding − exited ≈ Δ holder_count


# Keys "1h" / "24h" / "7d" are not identifiers, so this one uses the functional form.
HolderGrowth = TypedDict(
    "HolderGrowth",
    {
        "1h": Optional[HolderGrowthWindow],
        "24h": Optional[HolderGrowthWindow],
        "7d": Optional[HolderGrowthWindow],
        "note": str,
    },
    total=False,
)
"""The ``holder_growth`` object on ``GET /rhc/tokens/{address}/holders``.

Entered / exited holders per window, read from the ``Transfer``-log fold
(``first_seen_block`` + ``last_block``, zero-balance rows retained). The whole
object is ``None`` only if the growth read failed; a single window is ``None``
when the chain had no ingested trades in it. Access as ``growth["24h"]``.
"""


class RhcHolderLabelCoverage(TypedDict, total=False):
    """Per-label evidence: ``evaluated == False`` means no sufficient evidence, NOT a verified negative."""

    evaluated: bool
    reason: str


class RhcHolderWalletFlags(TypedDict, total=False):
    """Per-holder flags (only with ``include_wallet_flags=True``; ``None`` for pools, burns,
    invalid addresses or an unavailable source). RHC has no sniper or wallet-level bundler
    classifier: ``is_sniper`` / ``is_bundler`` are always ``None``."""

    is_sniper: Optional[bool]
    is_bundler: Optional[bool]
    is_kol: bool
    is_alpha_tracked: bool
    likely_bot: Optional[bool]
    is_dumper: bool
    dump_cluster_as_of: Optional[str]
    label_coverage: Dict[str, RhcHolderLabelCoverage]


class RhcTokenHolder(TypedDict, total=False):
    """One holder row. ``balance`` is a raw uint256 decimal STRING: do not coerce it to a float."""

    holder: str
    balance: str
    share: Optional[float]  # balance / non-burned supply (pools INCLUDED); None on burn rows
    share_of_supply: Optional[float]  # balance / total folded supply (pools and burns included); None = unknown
    share_of_circulating: Optional[float]  # concentration basis; None on pool/burn rows or unknown
    last_block: Optional[int]
    is_pool: bool
    is_burn: bool
    is_deployer: bool
    wallet_flags: Optional[RhcHolderWalletFlags]  # only with include_wallet_flags=True


class RhcHolderWalletFlagsMeta(TypedDict, total=False):
    """``wallet_flags_meta`` (only with ``include_wallet_flags=True``, current page only). Open: the server may add keys."""

    status: str  # available | partial | unavailable
    rule_version: str
    source: str
    labels_without_rhc_source: List[str]  # ["sniper", "bundler"]: always None on this chain
    skipped_known_pools_and_burns: int
    population: str
    note: str
    read_scope: str


class RhcHolderConcentration(TypedDict, total=False):
    """Concentration, nested under ``concentration`` (not top-level fields).

    Every value is a ratio 0-1, including the fields named ``_pct``.
    ``top1_share`` / ``top10_share`` / ``top50_share`` / ``hhi`` / ``deployer_pct``:
    against circulating supply (pools and burns excluded). ``pool_held_pct`` /
    ``burned_pct``: against all positive balances (pools and burns included).
    ``holder_count`` is ``None`` (never 0) without fold data: read ``holder_count_status``.
    """

    holder_count: Optional[int]
    holder_count_status: str  # measured | not_indexed | unknown
    circulating: Optional[str]  # raw uint256 decimal string
    top1_share: Optional[float]
    top10_share: Optional[float]
    top50_share: Optional[float]
    hhi: Optional[float]
    pool_held_pct: Optional[float]
    burned_pct: Optional[float]
    deployer_pct: Optional[float]


class RhcHolderHistoryCoverage(TypedDict, total=False):
    """Per-token history continuity of the Transfer-log fold (present only when the server's coverage read is on)."""

    state: str  # verified_interval | recovery_pending | partial_history
    history: str
    reason: Optional[str]
    fold_from_block: Optional[int]
    compared_at_block: Optional[int]
    verified_at_block: Optional[int]


class RhcHolderReconciliation(TypedDict, total=False):
    """``recon_supply`` vs ``chain_supply`` at ``recon_block`` (supplies are raw uint256 decimal strings)."""

    recon_ok: bool
    recon_supply: Optional[str]
    chain_supply: Optional[str]
    recon_block: Optional[int]
    checked_at: Optional[str]


class RhcHolderSource(TypedDict, total=False):
    """Method, sweep cursor and completeness of the holder fold."""

    method: str  # erc20_transfer_log_replay
    scanned_to_block: Optional[int]
    backfill_complete: bool
    last_sweep_at: Optional[str]
    note: str


class RhcTokenHoldersResponse(TypedDict, total=False):
    """``GET /rhc/tokens/{address}/holders`` (PRO+). **Check ``verified`` first**: ``True`` only
    when the reconstructed supply equals on-chain ``totalSupply()`` at a pinned block."""

    chain: str  # "robinhood"
    token_address: str
    verified: bool
    unverified_reason: Optional[str]
    holders: List[RhcTokenHolder]
    count: int
    limit: int
    offset: int
    has_more: bool
    next_after: Optional[str]  # keyset cursor: pass unchanged as `after`; None on the last page
    after: Optional[str]  # echo of the cursor this page was read from
    concentration: Optional[RhcHolderConcentration]
    share_basis: Dict[str, Any]
    holder_growth: Optional[HolderGrowth]
    history_coverage: RhcHolderHistoryCoverage  # only when the server's coverage read is on
    reconciliation: Optional[RhcHolderReconciliation]
    source: RhcHolderSource
    wallet_flags_meta: RhcHolderWalletFlagsMeta  # only with include_wallet_flags=True
    data_contract: DataContract  # rhc-holders.v1; absent on older servers


# ── /rhc/tokens/{address}/early-buyers ──


class ScoutScore(TypedDict, total=False):
    """RHC KOL scout score as of ``as_of`` (no input after it). ``scout_tier`` None below 30 first touches."""

    as_of: str
    first_touches_30d: int
    avg_followers_4h: Optional[float]
    swarm_3plus_pct: Optional[float]
    swarm_5plus_pct: Optional[float]
    scout_tier: Optional[str]  # "S" | "A" | "B" | "C"


class EarlyBuyer(TypedDict, total=False):
    """One ranked early buyer on ``GET /rhc/tokens/{address}/early-buyers``.

    ``realized_eth`` is ``sold_eth - bought_eth`` and is a PROFIT only when
    ``position == "closed"``; an open position shows a negative figure because
    the buyer has spent and not sold. ``balance`` is a raw uint256 STRING.
    """

    rank: int  # 1 = first buyer observed
    wallet: str
    first_buy_at: Optional[str]
    first_buy_block: Optional[int]
    still_holding: Optional[bool]  # None when holder read/reconciliation fails (unknown, never false)
    balance: Optional[str]  # Raw observed fold balance; not necessarily a pinned/recent chain-head proof
    holding_status: str  # "verified_nonzero" | "verified_zero" | "unverified" (source reconciliation only)
    holding_reason: str  # e.g. "holder_read_failed" or "supply_reconciliation_unverified"
    position: str  # "closed" | "open" | "unknown"
    bought_eth: Optional[float]
    sold_eth: Optional[float]
    realized_eth: Optional[float]
    trades: Optional[int]
    avg_entry_mc_usd: Optional[float]
    is_kol: Optional[bool]  # include_scout_scores only; None = unknown
    scout_score: Optional[ScoutScore]  # include_scout_scores only; as of this buyer's first_buy_at


class EarlyBuyersSummary(TypedDict, total=False):
    ranked: int
    with_holding_data: int
    still_holding: int
    exited: int  # only source-verified zero balances
    unknown_holding: int  # not evidenced, never classified as exited
    closed_positions: int
    realized_eth_closed_only: Optional[float]


class EarlyBuyersResponse(TypedDict, total=False):
    """``GET /rhc/tokens/{address}/early-buyers`` (PRO+).

    An empty ``early_buyers`` list comes with a ``note``: the token is not yet
    ranked (the ranking is recomputed daily), never "it had no early buyers".
    ``still_holding`` is exact only when ``holdings_verified`` is true.
    """

    chain: str  # "robinhood"
    token_address: str
    early_buyers: List[EarlyBuyer]
    count: int
    computed_at: Optional[str]
    holdings_verified: Optional[bool]
    holder_recon_block: Optional[int]  # previous supply-reconciliation reference, not an atomic read
    holder_recon_checked_at: Optional[str]
    onchain_balance_verification: Optional[dict]  # ULTRA+ pinned Hood block, all wallets checked or 503
    summary: Optional[EarlyBuyersSummary]
    scout_scores_status: str  # include_scout_scores only: "ok" | "unavailable" | "timeout" | "error"
    scout_scores_note: str
    note: str


# ── /rhc/deployer-hunter/leaderboard ──


class DeployerRow(TypedDict, total=False):

    deployer_address: str
    tokens_deployed: int
    graduated: int  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    graduation_rate: float  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    runners: int  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    runner_rate: float  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    best_peak_mc_usd: Optional[float]  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    launchpads: List[str]  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    tier: str
    rule_version: Optional[str]  # "v2.0" ("v1" only during an operator rollback)
    resolved_launches: Optional[int]
    organic_runners: Optional[int]
    recent_rate: Optional[float]  # organic runner rate over the last 10 resolved launches
    survival_1h_rate: Optional[float]
    survival_sample: Optional[int]
    manipulation_status: Optional[str]  # none | suspected | manipulated
    confidence: Optional[str]  # high | medium | low
    lifetime_rate: Optional[float]  # organic_runners / resolved_launches
    recent_resolved: Optional[int]
    recent_organic: Optional[int]
    recent_results: Optional[List[Dict[str, Any]]]  # [{token, organic, peak_mc_usd, survived_1h}]
    independent_traders_median: Optional[float]
    manipulation_confidence: Optional[float]
    unsafe_recent_share: Optional[float]
    cohort_7777_share: Optional[float]
    instant_bundled_share: Optional[float]
    first_deploy_at: Optional[str]
    last_deploy_at: Optional[str]  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    history_days: Optional[float]
    coverage: Optional[Dict[str, Any]]
    computed_at: Optional[str]
    tier_reasons: Optional[List[str]]  # v2 only (RHC_DEPLOYER_REPUTATION=v2): gate codes, empty for elite; absent in v1 responses


class DeployerLeaderboardResponse(TypedDict, total=False):
    chain: str
    rule_version: str
    sort: str
    sort_requested: str  # only when a pre-v2 sort name was mapped
    sort_note: str
    deployers: List[DeployerRow]
    total: int
    limit: int
    offset: int
    has_more: bool


# ── /rhc/deployer-hunter/{address} ──


class DeployerProfileRow(TypedDict, total=False):
    deployer_address: str
    tokens_deployed: int
    curve_tokens: int
    graduated: int  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    bonding_rate: Optional[float]
    runners: int  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    runner_rate: float  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    best_peak_mc_usd: Optional[float]  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    launchpads: List[str]  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    first_deploy_at: Optional[str]
    last_deploy_at: Optional[str]  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    tier: str
    # Deployer Hunter v2 only (RHC_DEPLOYER_REPUTATION=v2); absent in the default v1 response.
    rule_version: Optional[str]  # "v2.0" ("v1" only during an operator rollback)
    resolved_launches: Optional[int]
    organic_runners: Optional[int]
    recent_rate: Optional[float]  # organic runner rate over the last 10 resolved launches
    survival_1h_rate: Optional[float]
    survival_sample: Optional[int]
    manipulation_status: Optional[str]  # none | suspected | manipulated
    confidence: Optional[str]  # high | medium | low
    lifetime_rate: Optional[float]  # organic_runners / resolved_launches
    recent_resolved: Optional[int]
    recent_organic: Optional[int]
    recent_results: Optional[List[Dict[str, Any]]]  # [{token, organic, peak_mc_usd, survived_1h}]
    independent_traders_median: Optional[float]
    manipulation_confidence: Optional[float]
    unsafe_recent_share: Optional[float]
    cohort_7777_share: Optional[float]
    instant_bundled_share: Optional[float]
    history_days: Optional[float]
    coverage: Optional[Dict[str, Any]]
    computed_at: Optional[str]
    tier_reasons: Optional[List[str]]  # v2 only (RHC_DEPLOYER_REPUTATION=v2): gate codes, empty for elite; absent in v1 responses


class DeployerRecentToken(TypedDict, total=False):
    address: str
    symbol: Optional[str]
    name: Optional[str]
    launchpad: Optional[str]
    is_graduated: Optional[bool]
    graduated_at: Optional[str]
    graduated_pool: Optional[str]
    first_seen_at: Optional[str]
    market_cap_usd: Optional[float]
    peak_mc_usd: Optional[float]
    peak_mc_at: Optional[str]
    outcome: Optional[RhcTokenOutcome]


class RhcDeployerActivity(TypedDict, total=False):
    """Deployer Hunter v2 only (rhc/049). Never changes the tier."""
    state: str  # "active" | "dormant" | "no_launches"
    last_launch_at: Optional[str]  # None only when state == "no_launches"
    days_since_last_launch: Optional[float]
    launches_7d: int
    launches_30d: int
    window_days: int  # 7
    as_of: Optional[str]


class DeployerProfileResponse(TypedDict, total=False):
    chain: str
    is_deployer: bool
    address: str
    deployer: Optional[DeployerProfileRow]
    recent_tokens: List[DeployerRecentToken]
    recent_tokens_count: int
    # v2 only. None = NOT MEASURED (unavailable or not enabled); never means dormant.
    activity: Optional[RhcDeployerActivity]


# ── /rhc/deployer-hunter/{address}/trajectory ──


class TrajectoryStreak(TypedDict, total=False):
    type: str  # "bond" | "fail" | "none"
    count: int


class TrajectoryWindow(TypedDict, total=False):
    window_end: int
    bond_rate: float


class TrajectoryStretch(TypedDict, total=False):
    start_index: int
    end_index: int
    bond_rate: float


class DeployerTrajectory(TypedDict, total=False):
    current_streak: TrajectoryStreak
    longest_bond_streak: int
    longest_fail_streak: int
    rolling_bond_rates: List[TrajectoryWindow]
    trend: str  # "improving" | "declining" | "stable"
    avg_days_between_deploys: Optional[float]
    avg_recovery_tokens: Optional[float]
    best_stretch: Optional[TrajectoryStretch]
    worst_stretch: Optional[TrajectoryStretch]
    total_tokens_analyzed: int


class DeployerTrajectoryResponse(TypedDict, total=False):
    chain: str
    is_deployer: bool
    address: str
    deployer: Optional[DeployerRow]
    success_metric: str
    rule_version: str
    trajectory: Optional[DeployerTrajectory]
    truncated: bool


# ── /rhc/deployer-hunter/{address}/tokens ──


class DeployerTokenRow(TypedDict, total=False):
    address: str
    symbol: Optional[str]
    name: Optional[str]
    launchpad: Optional[str]
    deployer_source: Optional[str]
    is_graduated: Optional[bool]
    graduated_at: Optional[str]
    first_seen_at: Optional[str]
    market_cap_usd: Optional[float]
    peak_mc_usd: Optional[float]
    peak_mc_at: Optional[str]
    liquidity_usd: Optional[float]
    outcome: Optional[RhcTokenOutcome]


class DeployerTokensResponse(TypedDict, total=False):
    chain: str
    is_deployer: bool
    address: str
    deployer: Optional[DeployerRow]
    tokens: List[DeployerTokenRow]
    total: int
    limit: int
    offset: int
    has_more: bool
    sort: str
    sort_scope: str  # only present when sort='peak_mc_usd' (page-scoped ordering)
    launches_24h: "DeployerLaunches24h"  # only with include_launches_24h=True


class DeployerLaunches24h(TypedDict, total=False):
    """Launches observed in our index over a rolling UTC 24 h window (not chain-complete).

    ``count`` is ``None`` (never 0) unless ``status`` is ``'observed'``.
    """

    window_start: str
    window_end: str
    count: Optional[int]
    status: str  # observed | source_unavailable | over_budget | source_incomplete | untracked_deployer
    completeness: str  # indexed_observations_only
    provenance: str
    row_cap_per_source: int
    source_rows: Dict[str, int]


# ── /rhc/deployer-hunter/best-tokens ──


class BestTokenDeployer(TypedDict, total=False):
    address: str
    tier: str
    graduation_rate: Optional[float]  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    runner_rate: Optional[float]  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    tokens_deployed: int
    rule_version: Optional[str]  # "v2.0" ("v1" only during an operator rollback)
    resolved_launches: Optional[int]
    organic_runners: Optional[int]
    recent_rate: Optional[float]  # organic runner rate over the last 10 resolved launches
    survival_1h_rate: Optional[float]
    survival_sample: Optional[int]
    manipulation_status: Optional[str]  # none | suspected | manipulated
    confidence: Optional[str]  # high | medium | low


class BestToken(TypedDict, total=False):
    address: str
    symbol: Optional[str]
    name: Optional[str]
    launchpad: Optional[str]
    first_seen_at: Optional[str]
    is_graduated: Optional[bool]
    market_cap_usd: Optional[float]
    peak_mc_usd: Optional[float]
    peak_mc_at: Optional[str]
    liquidity_usd: Optional[float]
    outcome: Optional[RhcTokenOutcome]
    deployer: Optional[BestTokenDeployer]


class BestTokensResponse(TypedDict, total=False):
    chain: str
    tokens: List[BestToken]
    period: str
    limit: int
    reputable_deployers: int
    candidates_scanned: int
    truncated: bool


# ── /rhc/deployer-hunter/stats ──


class DeployerTierCount(TypedDict, total=False):
    deployers: int
    tokens: int


class DeployerStatsResponse(TypedDict, total=False):
    chain: str
    total_deployers: int
    total_tokens: int
    reputable_deployers: int
    by_tier: dict  # tier -> DeployerTierCount
    spam_token_share: Optional[float]
    alerts_24h: int
    alerts_7d: int
    rule_version: str
    tier_rules: dict
    graduation_definition: str
    runner_definition: str
    organic_runner_definition: str


# ── /rhc/deployer-hunter/alerts ──


class DeployerAlert(TypedDict, total=False):
    id: str
    deployer_address: str
    token_address: Optional[str]
    token_symbol: Optional[str]
    token_name: Optional[str]
    alert_type: str  # "new_deploy" | "graduated"
    title: Optional[str]
    message: Optional[str]
    launchpad: Optional[str]
    tier: Optional[str]  # CURRENT tier, resolved at read time
    deployer_reputation: Optional[RhcDeployerReputationSummary]
    token_outcome: Optional[RhcTokenOutcome]
    tier_at_alert: Optional[str]  # snapshot written when the alert fired
    tier_is_stale: bool
    mc_at_alert: Optional[float]
    current_mc_usd: Optional[float]
    liquidity_usd: Optional[float]
    liquidity_basis: str  # "v4_virtual_ceiling" | "measured"
    risk: Optional[RhcTokenRiskSummary]  # None = not assessed (NOT safe)
    priority: str  # "high" | "medium"
    is_active: bool
    created_at: str
    event_at: Optional[str]


class DeployerAlertsResponse(TypedDict, total=False):
    chain: str
    alerts: List[DeployerAlert]
    limit: int
    offset: int
    tradability_filter: str
    liquidity_note: str
    next_event_at: Optional[str]
    next_before: Optional[str]
    next_cursor: Optional[str]  # pass as ``cursor``; None = end of feed
    has_more: bool
    scan: ScanMeta
    data_age_seconds: Optional[int]


# ── /rhc/deployer-hunter/{address}/history ──


class DeployerHistoryToken(TypedDict, total=False):
    address: str
    symbol: Optional[str]
    name: Optional[str]
    launchpad: Optional[str]
    is_graduated: Optional[bool]
    graduated_at: Optional[str]
    graduated_pool: Optional[str]
    first_seen_at: Optional[str]
    market_cap_usd: Optional[float]
    peak_mc_usd: Optional[float]
    peak_mc_at: Optional[str]
    outcome: Optional[RhcTokenOutcome]


class DeployerHistoryResponse(TypedDict, total=False):
    chain: str
    is_deployer: bool
    address: str
    deployer: Optional[DeployerRow]
    tokens: List[DeployerHistoryToken]
    total: int
    limit: int
    offset: int
    has_more: bool


# ── /rhc/deployer-hunter/recent-bonds ──


class RecentBondToken(TypedDict, total=False):
    address: str
    symbol: Optional[str]
    name: Optional[str]
    launchpad: Optional[str]
    is_graduated: Optional[bool]
    deployer_address: Optional[str]
    deployer_tier: Optional[str]
    first_seen_at: Optional[str]
    market_cap_usd: Optional[float]
    peak_mc_usd: Optional[float]
    peak_mc_at: Optional[str]


class RecentBondsResponse(TypedDict, total=False):
    chain: str
    graduation_mc: int
    tokens: List[RecentBondToken]
    limit: int
    next_peak_mc_at: Optional[str]
    next_cursor: Optional[str]  # pass as ``cursor``; None = end of feed
    has_more: bool
    scan: ScanMeta


# ── POST /rhc/token/batch ──


class TokenBatchEntry(TypedDict, total=False):
    address: str
    found: bool
    # "ok" | "no_price_yet" | "mc_unavailable" | "not_seen_yet" (found=False):
    # why a price field is null.
    status: str
    hint: str  # found=False only
    symbol: Optional[str]
    name: Optional[str]
    decimals: Optional[int]
    launchpad: Optional[str]
    is_graduated: Optional[bool]
    graduated_at: Optional[str]
    first_seen_at: Optional[str]
    price_usd: Optional[float]
    market_cap_usd: Optional[float]
    fdv_usd: Optional[float]
    liquidity_usd: Optional[float]
    liquidity_source: str  # "pool_balances" | "v4_virtual_ceiling" | "bonding_curve_reserve" | "unknown_venue"
    liquidity_status: str  # "available" | "verified_zero" | "unavailable"
    peak_mc_usd: Optional[float]
    peak_mc_at: Optional[str]
    primary_dex: Optional[str]
    last_trade_time: Optional[str]
    deployer: Optional[dict]


class TokenBatchResponse(TypedDict, total=False):
    chain: str
    tokens: List[TokenBatchEntry]
    requested: int
    found: int


# ── POST /rhc/tokens/batch/buyer-quality ──


class BatchBuyerQualityResponse(TypedDict, total=False):
    chain: str
    tokens: List[dict]  # BuyerQualityResponse-shaped, or {token_address, error}
    requested: int
    scored: int
    max_addresses: int
    coverage: dict


# ── /rhc/kol/coordination ──


class CoordinationKol(TypedDict, total=False):
    evm_address: str
    name: Optional[str]
    twitter_url: Optional[str]
    buy_eth: float
    sell_eth: float
    exited: bool


class CoordinationToken(TypedDict, total=False):
    token_address: str
    token_symbol: Optional[str]
    token_name: Optional[str]
    launchpad: Optional[str]
    is_graduated: Optional[bool]
    deployer_tier: Optional[str]
    token_age_minutes: Optional[int]
    kol_count: int
    total_buys: int
    buy_eth: float
    sell_eth: float
    net_eth: float
    signal: str  # "accumulating" | "distributing"
    exited_count: int
    holders_count: int
    first_buy_at: str
    last_buy_at: str
    time_to_consensus_sec: int
    market_cap_usd_at_first_buy: Optional[float]
    current_mc_usd: Optional[float]
    peak_mc_usd: Optional[float]
    liquidity_usd: Optional[float]
    liquidity_basis: str  # "v4_virtual_ceiling" | "measured"
    kols: List[CoordinationKol]


class CoordinationResponse(TypedDict, total=False):
    chain: str
    coordination: List[CoordinationToken]
    count: int
    period: str
    min_kols: int


# ── /rhc/kol/first-touches ──


class FirstTouchKol(TypedDict, total=False):
    evm_address: str  # ULTRA/BUSINESS only
    name: Optional[str]
    twitter_url: Optional[str]


class FirstTouchEvent(TypedDict, total=False):
    token_address: str
    token_symbol: Optional[str]
    token_name: Optional[str]
    launchpad: Optional[str]
    is_graduated: Optional[bool]
    first_buy_at: str
    eth_amount: Optional[float]
    token_amount: Optional[float]
    tx_hash: str
    token_age_minutes: Optional[int]
    market_cap_usd_at_first_buy: Optional[float]
    price_usd_at_first_buy: Optional[float]
    current_mc_usd: Optional[float]
    peak_mc_usd: Optional[float]
    first_kol: FirstTouchKol


class FirstTouchesResponse(TypedDict, total=False):
    chain: str
    events: List[FirstTouchEvent]
    count: int
    next_before: Optional[str]
    next_cursor: Optional[str]  # pass as ``cursor``; None on the legacy path / at the end
    has_more: Optional[bool]  # exact; None when the server is on the legacy path
    data_age_seconds: Optional[int]


# ── /rhc/alpha-wallets ──


class AlphaWallet(TypedDict, total=False):
    wallet: str
    classification: str  # "bot" | "smart_money" | "trader"
    is_known_kol: bool
    trades: int
    tokens: int
    buy_eth: float
    sell_eth: float
    net_eth: float
    win_rate: Optional[float]
    memecoin_share: Optional[float]
    avg_trade_mc_usd: Optional[float]
    last_trade_at: Optional[str]
    zero_cost_share: Optional[float]  # share of ETH extracted from never-bought tokens; None = never sold


class AlphaAttribution(TypedDict, total=False):
    attribution_complete_from: str
    note: str


class AlphaWalletsResponse(TypedDict, total=False):
    chain: str
    wallets: List[AlphaWallet]
    total: int
    limit: int
    offset: int
    has_more: bool
    attribution: AlphaAttribution


# ── /rhc/copytrade/subscriptions ──


class CopyTradeSubscription(TypedDict, total=False):
    id: int
    name: Optional[str]
    source_wallets: List[str]  # lowercase 0x — the API lowercases on write
    min_trade_eth: float
    only_action: str  # "buy" | "sell" | "both"
    sizing_mode: str  # "fixed" | "proportional" | "percent_source"
    sizing_amount: float  # ETH when sizing_mode == "fixed", else a multiplier
    delivery_mode: str  # "webhook" | "websocket" | "both"
    webhook_url: Optional[str]
    is_active: bool
    created_at: str
    updated_at: str
    # Added 2026-09-22 (absent on older servers). Under the legacy "kol_only"
    # engine only TRACKED Robinhood Chain KOL wallets (kol_evm_wallets, the set
    # behind /rhc/kol/wallets) fire and ``source_wallets_untracked`` lists the
    # ones that never will. Production runs "any_wallet" since 2026-10-04: both
    # lists are deprecated KOL enrichment and every valid wallet fires. Both
    # are None when the server could not read the reference set (see warnings).
    source_wallets_tracked: Optional[List[str]]
    source_wallets_untracked: Optional[List[str]]
    warnings: List["CopyTradeRuleWarning"]  # present only when something needs attention
    # Added 2026-10-02 (absent on older servers): whether the rule can fire at
    # all, separate from is_active (your switch). "eligible" | "no_tracked_sources"
    # (kept, but can never fire) | "unknown" (tracking read failed; never
    # assumed eligible).
    # 2026-10-04: under source_admission "any_wallet" any valid source wallet is
    # followed (KOL or not; source_wallets_tracked/_untracked are deprecated
    # enrichment) and the non-eligible states are infrastructure only:
    # "monitoring_pending" | "monitoring_unavailable" | "source_capacity_unavailable".
    operational_state: str
    source_admission: str  # "kol_only" | "any_wallet" (2026-10-04; absent = unknown/legacy)
    monitoring_reasons: List[str]  # present only with "monitoring_unavailable"
    # Added 2026-12-06 (absent on older servers): live delivery of this rule's
    # signals over the last 7 days. None = summary unavailable (unknown, not 0).
    delivery_7d: Optional["CopyTradeDelivery7d"]


class CopyTradeDelivery7d(TypedDict):
    window_days: int
    signals: int  # created in the window
    delivered: int  # written to a live socket or accepted by the webhook
    not_delivered_ws_not_connected: int  # no WebSocket connection was open
    not_delivered_ws_not_subscribed: int  # connected, no matching subscription
    not_delivered_other: int
    last_signal_at: Optional[str]
    last_delivered_at: Optional[str]


class CopyTradeRuleWarning(TypedDict):
    code: str  # "untracked_source_wallets" | "source_wallet_tracking_unavailable" | "signals_not_delivered_ws_not_connected" | "signals_not_delivered_ws_not_subscribed"
    message: str


class CopyTradeListResponse(TypedDict, total=False):
    chain: str
    subscriptions: List[CopyTradeSubscription]


class CopyTradeCreateResponse(TypedDict, total=False):
    chain: str
    subscription: CopyTradeSubscription
    webhook_secret: Optional[str]  # shown ONCE; None for websocket delivery
    note: str
    warnings: List[CopyTradeRuleWarning]  # mirror of subscription["warnings"]; absent when there is nothing to say


class CopyTradeGetResponse(TypedDict, total=False):
    chain: str
    subscription: CopyTradeSubscription
    warnings: List[CopyTradeRuleWarning]  # mirror of subscription["warnings"] (GET one / PATCH); absent when there is nothing to say


class DeletedResponse(TypedDict, total=False):
    """Every rule-engine DELETE returns this."""

    chain: str
    deleted: bool


# ── /rhc/copytrade/signals ──


class CopyTradeSignal(TypedDict, total=False):
    id: int
    subscription_id: int
    fired_at: str
    source_wallet: str  # the followed wallet whose trade fired the rule
    action: str  # "buy" | "sell"
    token_address: str
    token_symbol: Optional[str]
    token_name: Optional[str]
    source_eth_amount: Optional[float]  # size of the source trade
    suggested_eth_amount: Optional[float]  # size your sizing_mode implies
    price_usd: Optional[float]
    dex: Optional[str]
    tx_hash: str
    delivered: bool
    delivered_at: Optional[str]


class CopyTradeSignalsResponse(TypedDict, total=False):
    chain: str
    signals: List[CopyTradeSignal]
    count: int


# ── /rhc/price-alerts ──


class PriceAlert(TypedDict, total=False):
    id: int
    name: Optional[str]
    token_address: str
    token_symbol: Optional[str]
    baseline_mc_usd: float  # captured at creation — the alert is a delta from it
    drop_pct: float
    recovery_pct: Optional[float]  # None = dip-only, terminal alert
    status: str  # "watching" | "dipped" | "recovered" | "expired"
    dip_low_mc_usd: Optional[float]
    dip_fired_at: Optional[str]
    delivery_mode: str
    webhook_url: Optional[str]
    is_active: bool
    expires_at: str  # alerts self-expire 30 days after creation
    created_at: str
    updated_at: str


class PriceAlertListResponse(TypedDict, total=False):
    chain: str
    alerts: List[PriceAlert]


class PriceAlertFallbackPoll(TypedDict, total=False):
    fast: int
    slow: int


class PriceAlertEvaluation(TypedDict, total=False):
    """How RHC alerts are evaluated. Since 2026-09-15: event-driven off the
    ``rhc:dex_trade`` feed, with price-table polls (``fallback_poll_seconds``)
    and a trade-tape replay as safety nets — a few seconds, not sub-second like
    the Solana alerts. Older servers answered ``mode: "polled"``."""

    mode: str  # "event_driven" | "polled"
    trigger: str  # "rhc:dex_trade" (absent when polled)
    interval_seconds: int  # kept for compatibility: the fast fallback poll
    fallback_poll_seconds: PriceAlertFallbackPoll
    note: str


class PriceAlertCreateResponse(TypedDict, total=False):
    chain: str
    alert: PriceAlert
    webhook_secret: Optional[str]  # shown ONCE; None for websocket delivery
    evaluation: PriceAlertEvaluation
    note: str


class PriceAlertGetResponse(TypedDict, total=False):
    chain: str
    alert: PriceAlert


# ── /rhc/price-alerts/events ──


class PriceAlertEvent(TypedDict, total=False):
    id: int
    alert_id: int
    event_type: str  # "dip" | "recovery"
    fired_at: str
    token_address: str
    baseline_mc_usd: float
    current_mc_usd: float
    drop_pct_actual: Optional[float]
    dip_low_mc_usd: Optional[float]
    recovery_pct_actual: Optional[float]  # recovery events only
    delivered: bool
    delivered_at: Optional[str]


class PriceAlertEventsResponse(TypedDict, total=False):
    chain: str
    events: List[PriceAlertEvent]
    count: int


# ── /rhc/kol/coordination/alerts ──


class CoordinationAlertRule(TypedDict, total=False):
    id: str  # UUID
    name: Optional[str]
    min_kols: int
    window_minutes: int
    min_score: int
    cooldown_min: int
    score_jump_break: int
    min_mc_usd: Optional[float]
    max_mc_usd: Optional[float]
    delivery_mode: str
    webhook_url: Optional[str]
    is_active: bool
    created_at: str
    updated_at: str


class CoordinationAlertListResponse(TypedDict, total=False):
    chain: str
    rules: List[CoordinationAlertRule]


class CoordinationAlertScoring(TypedDict, total=False):
    """Which scorer components are real on RHC — ``earliness`` is defaulted."""

    score_version: str
    quality: str
    earliness: str
    note: str


class CoordinationAlertCreateResponse(TypedDict, total=False):
    chain: str
    rule: CoordinationAlertRule
    webhook_secret: Optional[str]  # shown ONCE; None for websocket delivery
    scoring: CoordinationAlertScoring
    note: str


class CoordinationAlertGetResponse(TypedDict, total=False):
    chain: str
    rule: CoordinationAlertRule


# ── /rhc/kol/first-touches/subscriptions ──


class FirstTouchFilters(TypedDict, total=False):
    """Push filters. NOT the Solana set: RHC has no scout score, so
    ``min_scout_tier`` / ``min_n_touches`` do not exist here. Unknown keys are
    rejected with a 400, not ignored."""

    kol: str  # lowercase 0x EVM address
    min_first_buy_eth: float
    min_kol_winrate: float  # 0–1, on CLOSED positions; never-sold KOLs drop out
    strategy: str  # "scalper" | "day_trader" | "swing" | "inactive" | "unscored"
    min_mc_usd: float
    max_mc_usd: float


class FirstTouchSubscription(TypedDict, total=False):
    id: str  # UUID
    name: Optional[str]
    filters: FirstTouchFilters
    delivery_mode: str
    webhook_url: Optional[str]
    is_active: bool
    created_at: str
    updated_at: str


class FirstTouchSubscriptionListResponse(TypedDict, total=False):
    chain: str
    subscriptions: List[FirstTouchSubscription]


class FirstTouchSubscriptionCreateResponse(TypedDict, total=False):
    chain: str
    subscription: FirstTouchSubscription
    webhook_secret: Optional[str]  # shown ONCE; None for websocket delivery
    note: str


class FirstTouchSubscriptionGetResponse(TypedDict, total=False):
    chain: str
    subscription: FirstTouchSubscription


# ── /rhc/wallet/{address} and friends ──
#
# Every figure here is ETH-denominated. Cost basis is FIFO over a rolling
# 90-day window, so "open" means FIFO-unmatched buys inside that window: a
# position opened before the window looks like a sell with no matching buy.
# ``cost_basis_observable_from`` and ``partial`` disclose exactly that.


class WalletStats(TypedDict, total=False):
    first_seen: Optional[str]
    last_seen: Optional[str]
    total_trades: int
    analyzed_trades: int  # denominator for every PnL figure
    unattributed_trades: int  # pre-2026-07-18 rows with NULL trader_eoa
    unsized_trades: int
    buys: int
    sells: int
    bought_eth: float
    sold_eth: float
    realized_pnl_eth: float
    unrealized_pnl_eth: float
    total_pnl_eth: float
    held_value_eth: float  # FIFO figure, NOT an on-chain balance (see holdings)
    unique_tokens: int
    open_positions: int  # FIFO-open; how many are still held is in holdings
    window_days: int
    partial: bool


class WalletFlags(TypedDict, total=False):
    is_kol: bool
    kol_name: Optional[str]
    is_deployer: bool
    deployer_tier: Optional[str]
    deployer_tokens: Optional[int]
    deployer_runner_rate: Optional[float]  # DEPRECATED: Deployer Hunter v1 metric, kept with its v1 value after the v2 cutover; not a v2 tier input
    deployer_organic_runner_rate: Optional[float]  # v2: organic runners / resolved launches
    deployer_resolved_launches: Optional[int]
    is_alpha_tracked: bool
    alpha_win_rate: Optional[float]
    alpha_net_eth: Optional[float]
    alpha_tokens_traded: Optional[int]
    likely_bot: Optional[bool]
    is_dumper: bool
    dump_cluster: Any
    early_buyer_tokens: int


class WalletDerived(TypedDict, total=False):
    win_rate: Optional[float]
    wins: int
    losses: int
    avg_trade_size_eth: Optional[float]
    is_active: bool


class WalletProfileResponse(TypedDict, total=False):
    chain: str
    address: str
    stats: WalletStats
    flags: WalletFlags
    top_tokens: List[Any]
    recent_trades: List[Any]
    derived: WalletDerived
    # Added 2026-10-02: on-chain verification of every FIFO-open position.
    # top_tokens[].holding_status carries the per-token status (None when the
    # token is FIFO-closed); top_tokens[].still_holding keeps its FIFO meaning.
    holdings: Optional["HoldingsSummary"]
    stats_unavailable: bool
    cache_hit: bool  # the wallet trio shares one snapshot cache


class WalletPnlSummary(TypedDict, total=False):
    realized_eth: float
    unrealized_eth: float
    total_pnl_eth: float
    total_bought_eth: float
    total_sold_eth: float
    wins: int
    losses: int
    win_rate: Optional[float]
    profit_factor: Optional[float]
    avg_hold_minutes: Optional[int]
    median_hold_minutes: Optional[int]
    max_drawdown_eth: float
    open_positions_count: int
    closed_positions_count: int
    total_tokens_traded: int
    best_realized: Optional[Any]
    worst_realized: Optional[Any]


class PnlCurvePoint(TypedDict, total=False):
    date: str
    day_pnl: float
    cumulative_pnl: float
    trades: int


class ClosedPosition(TypedDict, total=False):
    token_address: str
    token_symbol: Optional[str]
    buy_count: int
    sell_count: int
    bought_eth: float
    sold_eth: float
    pnl_eth: float
    roi_pct: Optional[float]
    hold_minutes: Optional[int]
    result: str  # 'win' | 'loss' | 'breakeven'
    first_trade: Optional[str]
    last_trade: Optional[str]


class OpenPosition(TypedDict, total=False):
    token_address: str
    token_symbol: Optional[str]
    token_name: Optional[str]
    launchpad: Optional[str]
    is_graduated: Optional[bool]
    token_amount: float
    cost_basis_eth: float
    avg_entry_price_eth: float
    current_price_eth: Optional[float]
    current_value_eth: Optional[float]
    unrealized_eth: Optional[float]
    unrealized_pct: Optional[float]
    current_mc_usd: Optional[float]
    liquidity_usd: Optional[float]
    # 'v4_virtual_ceiling' = bonding-curve ceiling, NOT withdrawable TVL.
    # Do not size an exit against it. 'measured' = real pool reserves.
    liquidity_basis: str
    buys_in_position: int
    realized_so_far_eth: float
    first_buy_at: Optional[str]
    last_buy_at: Optional[str]


class WalletPnlTimeBudget(TypedDict, total=False):
    budget_ms: int
    trades_read: int
    complete: bool  # always False


class WalletPnlNotes(TypedDict, total=False):
    denomination: str  # always 'ETH'
    cost_basis_observable_from: str
    data_through: Optional[str]
    trades_seen: int
    trades_analyzed: int
    trades_unattributed: int
    trades_unsized: int
    partial: bool
    partial_reason: str
    # Server 2026-11-22: present only when the 3-second answer budget ended the trade read (never cached).
    time_budget: WalletPnlTimeBudget


# `from` is a Python keyword, so the ?scope=recent range uses the functional TypedDict form (server 2026-11-22).
_WalletPnlScopeRange = TypedDict("_WalletPnlScopeRange", {"from": Optional[str], "to": Optional[str]}, total=False)


class WalletPnlResponse(_WalletPnlScopeRange, total=False):
    chain: str
    address: str
    window_days: int
    # "incomplete" when a position has no proven cost basis or consideration.
    completeness: str
    # proceeds_unattributed | unknown_consideration | missing_cost_basis | time_budget | scope_recent
    incomplete_reasons: List[str]
    # Server 2026-11-22, ?scope=recent only: PnL over the most recent trades (at most trade_cap).
    scope: str  # "recent_trades"
    trades_used: int
    trade_cap: int
    # from / to (oldest / newest trade covered) are declared on _WalletPnlScopeRange.
    # False = older trades exist or may exist (incomplete + scope_recent; open positions carry pre_scope_cost_basis "unknown").
    covers_full_window: bool
    truncated_by: Optional[str]  # "trade_cap" | "time_budget"
    summary: WalletPnlSummary
    pnl_curve: List[PnlCurvePoint]
    closed_positions: List[ClosedPosition]
    open_positions: List[OpenPosition]
    notes: WalletPnlNotes
    cache_hit: bool
    data_contract: DataContract  # server 2026-11 (rhc-wallet-pnl.v1); absent on older servers


class HoldingsSummary(TypedDict, total=False):
    """Proven-holdings view (server 2026-10-02): balanceOf from our own RHC node."""

    balance_source: str  # "rhc_node_multicall3"
    checked_at: str
    complete: bool  # False when any position is BALANCE_UNVERIFIED (no value)
    fifo_open_positions: int
    held: int
    partially_reduced: int
    transferred_or_disposed: int
    external_inflow: int
    unverified: int
    verified_value_eth: float  # proven balances x price; unverified/unpriced add 0
    unpriced_held: int
    cost_basis_held_eth: float
    unrealized_known_eth: float  # known-cost, still-held portion only
    cost_basis_not_held_eth: float  # FIFO lots no longer held; outcome unknown


class VerifiedOpenPosition(OpenPosition, total=False):
    """A /positions row: the FIFO position plus its on-chain check (2026-10-02).

    holding_status: "HELD" (within 0.5 % of FIFO) | "PARTIALLY_REDUCED" |
    "TRANSFERRED_OR_DISPOSED" (balance 0) | "EXTERNAL_INFLOW" (balance > FIFO;
    the excess has no cost basis) | "BALANCE_UNVERIFIED" (read failed: no value,
    never assumed held).
    """

    fifo_unmatched_amount: Optional[float]  # same as token_amount
    current_onchain_balance: Optional[float]  # None = not proven
    holding_status: str
    # "rpc_unavailable" | "call_failed" | "decimals_failed" | "over_cap" |
    # "decimals_mismatch" | "decimals_unknown"
    holding_unverified_reason: Optional[str]
    held_known_amount: Optional[float]
    external_inflow_amount: Optional[float]
    current_holding_value_eth: Optional[float]
    cost_basis_held_eth: Optional[float]
    unrealized_known_eth: Optional[float]
    cost_basis_not_held_eth: Optional[float]


class WalletPositionsSummary(TypedDict, total=False):
    open_positions: int  # FIFO-open; see holdings for what is still held
    total_cost_basis_eth: float
    total_current_value_eth: float  # FIFO figure; proven value = holdings.verified_value_eth
    total_unrealized_eth: float
    unpriced_positions: int  # excluded from the value/unrealized totals
    holdings: HoldingsSummary  # added 2026-10-02; absent on older servers


class WalletPositionsResponse(TypedDict, total=False):
    chain: str
    address: str
    window_days: int
    summary: WalletPositionsSummary
    positions: List[VerifiedOpenPosition]
    notes: Any


class WalletTrade(TypedDict, total=False):
    token_address: Optional[str]
    token_symbol: Optional[str]
    token_name: Optional[str]
    launchpad: Optional[str]
    action: Optional[str]  # 'buy' | 'sell'
    eth_amount: Optional[float]
    token_amount: Optional[float]
    price_native: Optional[float]
    price_usd: Optional[float]
    mc_usd_at_trade: Optional[float]
    dex: Optional[str]
    pool: Optional[str]
    router: Optional[str]
    method_selector: Optional[str]
    tx_hash: str
    log_index: int
    block_number: int
    block_time: str


class WalletTradesResponse(TypedDict, total=False):
    chain: str
    address: str
    trades: List[WalletTrade]
    count: int
    has_more: bool
    next_before: Optional[str]  # opaque keyset cursor


# ── /rhc/wallet-tracker/* ──
#
# Quotas are PER CHAIN: PRO 50 / ULTRA 100 / BUSINESS 500 RHC wallets,
# independent of the Solana watchlist. Addresses are stored lowercase to match
# ``rhc_trades.trader_eoa`` — a checksummed ``0xAbC…`` joins to nothing.


class TrackedWallet(TypedDict, total=False):
    wallet_address: str
    label: Optional[str]
    added_at: str


class WalletTrackerWatchlistResponse(TypedDict, total=False):
    chain: str
    wallets: List[TrackedWallet]
    count: int
    limit: int  # per-tier cap for this chain
    remaining: int


class WalletTrackerWalletResponse(TypedDict, total=False):
    chain: str
    wallet: TrackedWallet


class WalletTrackerRemovedResponse(TypedDict, total=False):
    chain: str
    removed: str  # the lowercased address


class TrackedWalletTrade(WalletTrade, total=False):
    trader_eoa: Optional[str]
    label: Optional[str]  # your watchlist label for that wallet


class WalletTrackerTradesResponse(TypedDict, total=False):
    chain: str
    trades: List[TrackedWalletTrade]
    count: int
    has_more: bool
    next_before: Optional[str]


class TrackedWalletStats(TypedDict, total=False):
    trades: int
    buys: int
    sells: int
    buy_eth: float
    sell_eth: float
    net_eth: float
    tokens_traded: int
    last_trade_at: Optional[str]


class TrackedWalletSummary(TrackedWallet, total=False):
    stats: TrackedWalletStats


class WalletTrackerSummaryResponse(TypedDict, total=False):
    chain: str
    period: str
    interval: str
    stats_unavailable: bool  # rollup timed out; stats are zeroed, not absent
    wallets: List[TrackedWalletSummary]


# Loose alias for callers who just want the raw dict.
JSON = Any

# ── /rhc/tokens/locks · /rhc/tokens/{address}/locks · /rhc/tokens/unlocks (2026-09-15) ──


class RhcLockNextUnlock(TypedDict, total=False):
    at: str
    kind: str  # cliff | final | tranche
    amount_raw: str
    amount: Optional[float]
    amount_usd: Optional[float]


class RhcLockProvider(TypedDict, total=False):
    """Who runs the lock contract (2026-10-02). Identity is decided by the
    locker CONTRACT ADDRESS, never by the family (an ABI shape forks copy).
    ``verified`` = a known provider deployment (HoodLock vault + vesting,
    Sablier Lockup v4, Titan Locker V2.1); ``compatible`` = the events match a
    known provider's ABI (``compatible_with``) but the operator is NOT
    identified, so ``id`` / ``website_url`` / ``lock_url`` are None;
    ``unverified`` = unknown. ``lock_url`` only where the per-lock page format
    is proven (HoodLock vault) — never guessed."""

    id: Optional[str]
    name: Optional[str]
    identity: str  # verified | compatible | unverified
    compatible_with: Optional[str]
    website_url: Optional[str]
    lock_url: Optional[str]


class RhcLockExplorer(TypedDict, total=False):
    """Blockscout links (independent evidence, 2026-10-02)."""

    locker_url: Optional[str]
    creation_tx_url: Optional[str]


class RhcTokenLock(TypedDict, total=False):
    """One lock / vesting contract. Raw amounts are decimal strings; ui / usd /
    pct are None when decimals or price are unknown. ``withdrawn_*`` is always
    None — withdrawals are not tracked on RHC (create-only tape). LP rows
    (``subject == "lp"``) carry LP-token / liquidity units (``amount_unit``)
    and never get usd, ``price_usd`` or % of supply."""

    lock_id: str
    locker: str
    locker_name: Optional[str]
    provider: RhcLockProvider
    explorer: RhcLockExplorer
    family: str
    family_name: str
    locker_lock_id: Optional[str]
    kind: str  # lock | vesting
    subject: str  # token | lp
    status: str  # active | completed
    token_address: str
    lp: Optional[Dict[str, Any]]
    sender: str
    recipient: Optional[str]
    tx_sender: Optional[str]
    name: Optional[str]
    amount_raw: Optional[str]
    amount: Optional[float]
    amount_usd: Optional[float]
    price_usd: Optional[float]
    amount_pct_of_supply: Optional[float]
    amount_unit: Optional[str]  # token | lp_token | liquidity | None (NFT position)
    locked_raw: Optional[str]
    locked: Optional[float]
    locked_usd: Optional[float]
    locked_pct_of_supply: Optional[float]
    unlocked_raw: Optional[str]
    unlocked: Optional[float]
    withdrawn_raw: None
    withdrawn: None
    start_at: Optional[str]
    cliff_at: Optional[str]
    end_at: Optional[str]
    seconds_until_end: Optional[int]  # 0 once completed; None without an end date
    seconds_until_next_unlock: Optional[int]
    cliff_amount_raw: Optional[str]
    cliff_amount: Optional[float]
    continuous: bool
    perpetual: bool
    schedule: Optional[List[Dict[str, Any]]]
    next_unlock: Optional[RhcLockNextUnlock]
    cancelable: Optional[bool]
    cancelable_by_sender: Optional[bool]
    transferable: Optional[bool]
    created_at: str
    created_at_estimated: bool
    block_number: int
    block_time: str
    tx_hash: str
    log_index: int
    layout_verified: bool
    token: Dict[str, Any]


class RhcLockCoverage(TypedDict, total=False):
    families: List[str]
    withdrawals_tracked: bool
    cancels_tracked: bool
    lp_locks: str
    note: str


class TokenLocksResponse(TypedDict, total=False):
    chain: str
    locks: List[RhcTokenLock]
    pagination: Dict[str, Any]
    stream: Dict[str, Any]
    coverage: RhcLockCoverage
    meta: Dict[str, Any]


class TokenLockSummaryResponse(TypedDict, total=False):
    chain: str
    token_address: str
    token: Dict[str, Any]
    summary: Dict[str, Any]
    locks: List[RhcTokenLock]
    coverage: RhcLockCoverage
    meta: Dict[str, Any]


class RhcTokenUnlock(TypedDict, total=False):
    unlock_at: str
    in_seconds: int
    event: str  # cliff | final | tranche
    amount_raw: str
    amount: Optional[float]
    amount_usd: Optional[float]
    amount_pct_of_supply: Optional[float]
    window_amount_raw: str
    window_amount: Optional[float]
    window_amount_usd: Optional[float]
    window_amount_pct_of_supply: Optional[float]
    token_address: str
    token: Dict[str, Any]
    lock: Dict[str, Any]


class TokenUnlocksResponse(TypedDict, total=False):
    chain: str
    window: Dict[str, str]
    unlocks: List[RhcTokenUnlock]
    pagination: Dict[str, Any]
    coverage: RhcLockCoverage
    meta: Dict[str, Any]


# ── data_contract (server 2026-11): trades, holders and wallet PnL ──


class DataContractIngestWatermark(TypedDict, total=False):
    """A position recorded by the WRITER of the source table (never a derived time)."""

    source: str  # signal_recovery_checkpoints | rhc_holder_fold | holder_index
    collector: str
    stream: str
    position: int
    position_unit: str  # "slot" | "block"
    position_time: Optional[str]
    recorded_at: Optional[str]
    recorded_age_seconds: Optional[int]
    semantics: str
    # Freshness bound: status "measured" (verified) only when recorded_age_seconds <= this (RHC trades 30 s).
    fresh_within_seconds: int
    # RHC trades / PnL only: rhc-dex-stream's state at its last swaps:committed write.
    writer_state: Optional["DataContractRhcWriterState"]


class DataContractRhcWriterState(TypedDict, total=False):
    """rhc-dex-stream's own state at its last checkpoint write (server 2026-11-21)."""

    head_block: Optional[int]
    lag_blocks: Optional[int]  # head_block - position
    binding: Optional[str]  # received | work | loss_owed | owed_window | reconnect_owed
    open_loss_owed_ranges: Optional[int]  # 0 = none open
    lowest_open_loss_owed_block: Optional[int]


class FifoJobTraderFifo(TypedDict, total=False):
    """FIFO block of one wallet (same as top-traders ``traders[].fifo``). Open lots are NOT balances."""

    realized_pnl_eth: float
    roi: Optional[float]
    cost_basis_matched_eth: float
    bought_eth: float
    sold_eth: float
    unmatched_sell_tokens: float
    cost_basis_complete: bool
    fifo_open_tokens: float
    open_cost_basis_eth: float
    sized_trades: int
    unpriced_trades: int
    unsized_trades: int


class FifoJobTrader(TypedDict, total=False):
    trader_eoa: str
    fifo: FifoJobTraderFifo


class FifoJobPollResponse(TypedDict, total=False):
    """``GET /rhc/fifo-jobs/{job_key}``. Only ``status == "ready"`` is complete; other states have ``traders == []``."""

    chain: str
    job_key: str
    status: str  # pending | ready | failed | expired | unknown
    complete: bool
    requested_at: Optional[str]
    completed_at: Optional[str]
    expires_at: Optional[str]
    retry_after_seconds: Optional[int]
    fifo_as_of: Optional[str]
    fifo_method_version: int
    traders: List[FifoJobTrader]
    count: int
    fifo_note: str


class DataContract(TypedDict, total=False):
    """Evidence vocabulary: "verified" | "inferred" | "unknown" (unknown is never zero)."""

    version: str  # rhc-trades.v1 | rhc-holders.v1 | rhc-wallet-pnl.v1 | ...
    assembled_at: str  # response assembly time, NOT source freshness
    source_as_of: Optional[str]
    source_as_of_evidence: str
    source_as_of_basis: str
    source_cursor: Optional[Dict[str, Any]]  # {"position": int, "unit": "slot" | "block"}
    # None when unmeasured or not applicable; present with "stale" (a lower bound, never verified).
    ingest_watermark: Optional[DataContractIngestWatermark]
    ingest_watermark_status: str  # measured | stale | unmeasured | not_applicable
    ingest_watermark_evidence: str
    ingest_note: str
    method: Dict[str, Any]
    coverage: Dict[str, Any]
    evidence: Dict[str, str]


# ── /rhc/tokens/{address}/risk ──


class RhcTaxSide(TypedDict, total=False):
    """One side of ``taxes`` (raw amounts are uint256 decimal strings; ``None`` tax = not measured, never 0)."""

    status: str  # measured (reconciling simulation) | declared (on-chain getter, never proves the paid rate) | unknown | not_assessed
    tax_bps: Optional[int]
    basis: Optional[str]  # simulated | declared_onchain | None (no route ran)
    declared: Optional[Dict[str, Any]]  # {"tax_bps", "contract", "helper", "block"}: the declared on-chain rate (Flap), else None
    conflict: Optional[Dict[str, int]]  # {"simulated_tax_bps", "declared_tax_bps"} when they differ by more than 50 bps (side unknown)
    amount_in_raw: Optional[str]  # sell: tokens sold; buy: tokens the pair sent out
    amount_received_raw: Optional[str]  # sell: tokens the pair received; buy: buyer balance increase
    estimated_weth_raw: Optional[str]  # native ETH (wei) from the same simulated swap: sell = received, buy = paid
    # fee the route took outside the token's tax (today only a uniswap-v4 hook), bps; 0 = proven nothing taken,
    # None = no such fee on this route (v2, v3, pons-v2, hookless v4) or not measured; LP fees are never route fees
    route_fee_bps: Optional[int]
    route_fee_source: Optional[Dict[str, str]]  # {"kind": "uniswap_v4_hook" | "launchpad_fee", "address": "0x…"}; None = no such fee on the route
    reason: Optional[str]
    # Optional "synthetic_fresh_wallet": this side is measured from a swap simulated by a fresh synthetic wallet;
    # absent for declared (Flap), unknown and not_assessed sides. The outcome holds for the tested wallet, route,
    # amount and block: a fresh test wallet cannot see owner-set per-wallet blocks, allow/deny lists,
    # holding-time, launch-age or volume limits, or later rate changes.
    wallet_scope: str


class RhcTokenTaxes(TypedDict, total=False):
    """Buy/sell tax measured on the token's own venue at one block (one real swap per side from a fresh
    wallet on uniswap-v2 / v3 / v4 / pons-v2; measured only when balances and transfer logs fully agree). Present only when the server enables it (``RHC_TAX_SIM``). Holds for
    that amount and block; not part of today's ``score`` (risk v2 scores it). Venues without a fixture-proven route: ``unknown``."""

    status: str  # measured | declared | unknown | not_assessed
    buy_tax_bps: Optional[int]
    sell_tax_bps: Optional[int]  # 10000 = a sell delivers nothing to the pair
    venue: Optional[str]
    pool: Optional[str]
    block: Optional[int]
    method: str  # eth_simulateV1_router_swap | onchain_declaration
    buy: RhcTaxSide
    sell: RhcTaxSide
    reason: Optional[str]


class RhcRiskLiquidity(TypedDict, total=False):
    primary_pool: Optional[str]
    dex: Optional[str]
    lp_custody: str  # scalar: burned | locked | at_risk | unknown (uniswap-v2 only)
    lp_burned_pct: Optional[float]  # percent 0-100 of the v2 LP supply at burn addresses; None = not measured
    custody_detail: Optional[Dict[str, Any]]  # lock-aware v2 custody, only when the server enables it
    confirmed_removals: Dict[str, Any]  # confirmed LP removals (proven EOA owner, last 7 days), only when the server enables it
    last_removed_at: Optional[str]


class RhcRiskSellability(TypedDict, total=False):
    sellable: str  # yes | no | unknown
    reason: Optional[str]
    # venue, pool, router, route, fee, amount_in, block, execution, amount_out, override_verified, reason and the
    # optional wallet_scope "synthetic_fresh_wallet" (the sell ran from a fresh synthetic wallet). The outcome holds
    # for the tested wallet, route, amount and block: a fresh test wallet cannot see owner-set per-wallet blocks,
    # allow/deny lists, holding-time, launch-age or volume limits, or later rate changes.
    simulation: Optional[Dict[str, Any]]


class RhcRiskAssessment(TypedDict, total=False):
    status: str  # complete | incomplete
    unknown_inputs: List[str]
    not_assessed: List[str]
    explanations: Dict[str, str]


class RhcTokenRiskResponse(TypedDict, total=False):
    """``GET /rhc/tokens/{address}/risk`` (PRO+). Today ``score`` covers contract capabilities and
    sellability only (holders, deployer, LP removals, bots, taxes and depth do not move it yet); risk
    v2 makes it the full safety score (higher is better, colour, alerts) and keeps the contract-only
    value as ``contract_score``. ``band``, ``top10_pct``, ``deployer_pct``, ``transfer_fee_bps`` and
    ``bot_dominated`` are not present yet: use ``token_holders()`` (``concentration``) and
    ``token_buyer_quality()`` (``quality.breakdown.bot_dominated``)."""

    chain: str  # "robinhood"
    token_address: str
    checked_at: str
    code_size: int
    is_contract: bool
    proxy: Dict[str, Any]  # kind, implementation, admin, upgradeable
    owner: Dict[str, Any]  # model (none | renounced | eoa | contract), address
    capabilities: Dict[str, Any]  # can_mint, can_pause, has_access_control, selectors_found
    liquidity: RhcRiskLiquidity
    sellability: RhcRiskSellability
    flags: List[str]
    score: Optional[int]  # 0-100, higher is better; today contract/sellability flags only (risk v2 widens it)
    buy_tax_bps: Optional[int]  # present only with ``taxes``
    sell_tax_bps: Optional[int]  # present only with ``taxes``
    taxes: RhcTokenTaxes
    assessment: RhcRiskAssessment
    coverage: Dict[str, Any]


# ── Wallet funding evidence (GET /rhc/wallet/{address}/funding) ─────────────


class FundingTransaction(TypedDict, total=False):
    tx: str
    explorer_url: str


class FundingTransfer(TypedDict, total=False):
    """Aggregated transfers of one asset from a funder. Raw amounts are exact integer strings."""

    asset: str  # "native" (ETH) or the ERC-20 contract
    symbol: Optional[str]
    decimals: Optional[int]
    amount_raw: str  # exact integer in raw units (uint256-safe)
    amount: Optional[str]  # exact decimal string when decimals are known
    transfer_count: int
    first_seen: str  # chain block time when resolved, else the collector's observation time
    last_seen: str
    transactions: List[FundingTransaction]


class FundingFunderLabel(TypedDict, total=False):
    label: str
    category: str
    verified: bool


class FundingConnectedWallet(TypedDict, total=False):
    address: str
    explorer_url: str
    tracked_as: List[str]  # KOL EVM wallet, elite/good deployer, ...
    transfers: List[FundingTransfer]


class SharedFunder(TypedDict, total=False):
    funder: str
    funder_explorer_url: str
    funder_label: Optional[FundingFunderLabel]
    service_funder: bool  # known exchange/service: common funding, not a connection signal
    to_this_wallet: List[FundingTransfer]
    connected_wallets: List[FundingConnectedWallet]


class FundingPagination(TypedDict, total=False):
    limit: int
    offset: int
    total: int
    has_more: bool


class FundingRelationships(TypedDict, total=False):
    """Cross-wallet counts for a funding source. **ULTRA+ only**: removed below
    ULTRA, so always treat it as optional. A failed read yields ``None`` counts
    (``status`` ``unavailable`` / ``deployer_count_unavailable``), never 0."""

    status: str  # ok | unavailable | deployer_count_unavailable
    same_source_wallet_count: Optional[int]
    same_source_deployer_count: Optional[int]
    counts_capped: bool  # True = a count hit the server cap and is a floor
    note: str


class DirectFunding(TypedDict, total=False):
    """Where THIS wallet was funded from. Additive; absent when the direct read
    fails. ``observed`` False = nothing observed within coverage (not evidence
    the wallet was never funded); ``None`` = the read was incomplete (unknown).
    ``native_funding`` / ``token_funding`` / ``sources[]`` are funding facts
    (PRO); each fact's ``relationships`` is ULTRA+ only."""

    observed: Optional[bool]
    coverage: str  # e.g. forward_only
    coverage_explanation: str
    observation_started_at: Optional[str]
    note: str
    asset_scope: Any
    native_funding: Optional[Dict[str, Any]]
    token_funding: Optional[Dict[str, Any]]
    sources: List[Dict[str, Any]]
    source_count: int
    source_count_capped: bool  # True = the count is a floor, never a total
    sources_limit: int
    sources_truncated: bool
    read_status: str  # ok | capped | incomplete
    freshness: Dict[str, Any]


class WalletFundingCoverage(TypedDict, total=False):
    """What the funding collector can see for THIS address."""

    state: str  # tracked | not_tracked | internal_transfers_not_visible
    currently_tracked: bool
    ever_tracked: bool
    address_kind: Optional[str]  # eoa | eoa_7702 | contract | unknown
    limitations: List[str]


class WalletFundingResponse(TypedDict, total=False):
    """``GET /rhc/wallet/{address}/funding`` (PRO+). Evidence of a funding
    connection, not proof of common ownership. ``status == "ok"`` with an empty
    ``shared_funders`` means none OBSERVED within coverage."""

    chain: str
    chain_id: str  # CAIP-2, e.g. eip155:4663
    native_asset: str
    address: str
    status: str  # ok | partial_coverage | not_tracked | collection_disabled | collection_stale | not_started
    summary: str
    shared_funders: List[SharedFunder]
    pagination: FundingPagination
    coverage: Dict[str, Any]
    disclaimer: str
    direct_funding: DirectFunding
    wallet_coverage: WalletFundingCoverage


# ── Token intelligence (GET /rhc/tokens/{address}/intelligence) ─────────────

#: Module ids a terminal can request (no default set).
TOKEN_INTELLIGENCE_MODULES = (
    "snapshot", "risk", "buyer_quality", "holders", "holder_count", "flow", "kol", "locks", "top_traders",
)
#: Per-module outcomes; a module without a real answer carries no ``data``.
TOKEN_INTELLIGENCE_STATUSES = ("ready", "partial_history", "unverified", "unavailable", "timeout")


class TokenIntelligenceProvenance(TypedDict, total=False):
    source: str
    chain: str
    upstream_status: Optional[int]
    cache: str  # hit | miss | none


class TokenIntelligenceCoverage(TypedDict, total=False):
    kind: str  # point_in_time | trade_derived
    historical_completeness: Optional[Dict[str, Any]]  # {threshold, observed, threshold_met}


class TokenIntelligenceStale(TypedDict, total=False):
    """Present only when the fresh read missed its deadline and the module answers
    its LAST real measurement (``status`` unverified, reason stale_measurement)."""

    served_from: str  # last_measurement | persisted_measurement
    measured_at: str
    measured_at_basis: str  # source_as_of | received_at
    age_seconds: int
    source: str
    refreshing: bool
    refresh_reason: str  # module_timeout | request_deadline
    previous_status: Optional[str]
    previous_reason: Optional[str]


class TokenIntelligenceModule(TypedDict, total=False):
    status: str  # ready | partial_history | unverified | unavailable | timeout
    reason: Optional[str]  # tier_required, not_found, module_timeout, stale_measurement, ...
    as_of: Optional[str]  # the source's own timestamp, never the request time
    provenance: TokenIntelligenceProvenance
    coverage: TokenIntelligenceCoverage
    limitations: List[str]
    data: Dict[str, Any]  # the source endpoint's body; absent when unavailable / timed out
    stale: TokenIntelligenceStale


class TokenIntelligenceResponse(TypedDict, total=False):
    """``GET /rhc/tokens/{address}/intelligence`` (PRO+). Only the requested
    modules are present in ``modules``; there is no global readiness claim."""

    contract_version: int  # 1
    chain: str  # robinhood-chain
    chain_id: int  # 4663
    address: str  # lowercased 0x
    address_format: str  # evm_hex
    native_asset: str  # ETH
    requested: List[str]
    generated_at: str  # response assembly time, not an observation time
    budget: Dict[str, Any]  # cost_used, cost_limit, max_modules, source_reads, module_timeout_ms, request_deadline_ms, concurrency
    summary: Dict[str, int]  # modules per status
    modules: Dict[str, TokenIntelligenceModule]

# ── Position watch: WS position:warnings (PRO+, both chains, live since 2026-12-09) ──
# Subscribe with filters {"mints": [...]} (Solana) and/or {"addresses": [...]}
# (Robinhood Chain); one union per connection, PRO 25 / ULTRA 100 / BUSINESS 250.
# Warning ``type`` values emitted today: "bundle_exit", "kol_sell",
# "unlock_available". NOT YET EMITTED (built, server flags off, ULTRA+ when
# activated): "liquidity_removed", "dev_sell". Treat an unknown type gracefully.
POSITION_WARNING_TYPES = (
    "bundle_exit",
    "kol_sell",
    "unlock_available",
    "liquidity_removed",  # NOT YET EMITTED (server flag off)
    "dev_sell",           # NOT YET EMITTED (server flag off)
)


class PositionWarningEvent(TypedDict, total=False):
    """``position:warning`` frame data (channel ``position:warnings``).

    ``detail`` per type: bundle_exit {cluster_id, threshold_pct, sold_fraction
    (0..1), wallet_count}; kol_sell Solana {wallet, kol_name, sol_amount,
    tx_signature} / RHC {wallet, eth_amount, tx_hash, log_index};
    unlock_available Solana {lock_account, program, unlock_at, amount_raw,
    locked_amount_raw, decimals} / RHC {lock_id, family, unlock_at, amount_raw,
    subject}. NOT YET EMITTED: liquidity_removed {dex, pool, provider,
    share_removed (0..1), share_basis "reserves" | "active_liquidity", plus
    chain-specific tx fields}; dev_sell {deployer_wallet, signature, slot,
    token_amount_raw, token_decimals, token_amount, quote_amount, quote_mint,
    venue, supply_pct (percent units, None = unknown)}.
    """
    id: str              # stable pw1:<source event type>:<source frame id>; dedupe on it
    type: str            # one of POSITION_WARNING_TYPES
    chain: str           # "solana" | "robinhood"
    token: str           # Solana mint or lowercased RHC address
    severity: str        # "high" | "medium" | "low"
    observed_at: Optional[str]
    source: Dict[str, Any]  # {channel, event, id}
    detail: Dict[str, Any]


class PositionStatusEvent(TypedDict, total=False):
    """``position:status`` frame data, sent after each subscribe on ``position:warnings``.

    ``sources`` rows: {event, type, chain, source_channel, delivered (False =
    your tier does not receive this source), last_source_event_at, replay
    ("not_in_v1" today), durable_history}.
    """
    version: int
    watching: Dict[str, int]  # {mints, addresses}
    cap_per_connection: int
    sources: List[Dict[str, Any]]
    gap_note: str


# ── Sell quote (contract sell-quote.v1, live since 2026-12-09) ──

class RhcSellQuoteVenue(TypedDict, total=False):
    """One venue's exact answer or closed refusal. Every amount is None when refused (never 0 for unknown)."""
    venue_model: str
    pool: str
    status: str                      # "ok" | "refused"
    reason: Optional[str]            # None when ok; one closed reason when refused
    reason_detail: Optional[str]
    retryable: bool
    quote_address: Optional[str]     # token received; 0x0000000000000000000000000000000000000000 = native ETH
    quote_decimals: Optional[int]
    amount_out_raw: Optional[str]    # amount received, exact integer string, raw quote units
    gross_out_raw: Optional[str]
    fees: Optional[Dict[str, str]]
    amount_out_eth_estimate: Optional[float]  # ESTIMATE (native ETH and WETH only today)
    amount_out_usd_estimate: Optional[float]
    estimate_status: Optional[str]   # "ok" | "native_price_unavailable" | "usd_price_unavailable" | "not_applicable"
    as_of_block: Optional[int]
    head_block: Optional[int]
    blocks_behind_head: Optional[int]
    age_ms: Optional[int]
    price_semantics: str             # "snapshot_not_guaranteed"


class RhcSellQuoteResponse(TypedDict, total=False):
    """``GET /api/v1/rhc/tokens/{address}/sell-quote`` response (contract ``sell-quote.v1``)."""
    contract: str                    # "sell-quote.v1"
    chain: str                       # "robinhood"
    address: str
    status: str
    reason: Optional[str]
    reason_detail: Optional[str]
    retryable: bool
    amount_in_raw: str
    token_decimals: Optional[int]
    price_semantics: str
    best_pool_by_quote: Dict[str, str]
    quotes: List[RhcSellQuoteVenue]
