import logging
import os

import requests
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

from bot.logging_config import setup_logging
from bot.orders import place_order
from bot.validators import validate_inputs

setup_logging()
logger = logging.getLogger(__name__)
load_dotenv()

API_KEY = os.getenv("API_KEY")
API_SECRET = os.getenv("API_SECRET")
TESTNET_BASE = "https://testnet.binancefuture.com/fapi/v1"

st.set_page_config(
    page_title="Nexus — Trading Terminal",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700&display=swap');

html, body, [class*="css"] {
    background-color: #0a0c0f !important;
    color: #c9d1d9;
    font-family: "Inter", sans-serif;
}

#MainMenu, footer, header { visibility: hidden; }

.block-container { padding: 2rem 2.5rem 3rem !important; max-width: 1400px !important; }

.page-title {
    font-family: "Inter", sans-serif;
    font-size: 26px; font-weight: 800;
    color: #e6edf3; letter-spacing: -0.5px;
    margin-bottom: 1.5rem;
    display: flex; align-items: center; gap: 10px;
}

.page-title span {
    font-size: 11px; font-weight: 400;
    font-family: "Inter", sans-serif;
    color: #3fb950;
    background: rgba(63,185,80,0.1);
    border: 1px solid rgba(63,185,80,0.25);
    padding: 3px 10px; border-radius: 20px;
    letter-spacing: 0.08em;
}

.metrics-strip {
    display: grid;
    grid-template-columns: 2fr 1fr 1fr 1fr;
    gap: 10px; margin-bottom: 1.25rem;
}

.metric-card {
    background: #0d1117;
    border: 1px solid #1c2128;
    border-radius: 10px;
    padding: 14px 18px;
    position: relative; overflow: hidden;
}

.metric-card::before {
    content: "";
    position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: #1c2128;
}
.metric-card.blue::before  { background: #1f6feb; }
.metric-card.green::before { background: #3fb950; }
.metric-card.red::before   { background: #f85149; }
.metric-card.amber::before { background: #e3b341; }

.metric-label {
    font-family: "Inter", sans-serif;
    font-size: 9px; color: #484f58;
    text-transform: uppercase; letter-spacing: 0.12em;
    margin-bottom: 8px;
}

.metric-value {
    font-family: "Inter", sans-serif;
    font-size: 20px; font-weight: 700;
    color: #e6edf3; line-height: 1;
}
.metric-value.green { color: #3fb950; }
.metric-value.red   { color: #f85149; }
.metric-value.blue  { color: #58a6ff; }
.metric-value.amber { color: #e3b341; }

.metric-sub {
    font-family: "Inter", sans-serif;
    font-size: 9px; color: #484f58; margin-top: 5px;
}

.chart-wrap {
    background: #0d1117;
    border: 1px solid #1c2128;
    border-radius: 10px;
    padding: 1rem 1.25rem 0.25rem;
    margin-bottom: 1.25rem;
}

.chart-header {
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: 0.25rem;
}

.chart-title {
    font-family: "Inter", sans-serif;
    font-size: 10px; color: #484f58;
    text-transform: uppercase; letter-spacing: 0.12em;
}

.live-dot {
    display: flex; align-items: center; gap: 5px;
    font-family: "Inter", sans-serif;
    font-size: 9px; color: #3fb950;
}

.live-dot::before {
    content: ""; width: 6px; height: 6px;
    background: #3fb950; border-radius: 50%;
    display: inline-block;
    animation: blink 2s ease infinite;
}

@keyframes blink { 0%,100% { opacity:1; } 50% { opacity:0.25; } }

.order-panel {
    background: #0d1117;
    border: 1px solid #1c2128;
    border-radius: 10px; overflow: hidden;
}

.order-panel-head {
    padding: 11px 16px; border-bottom: 1px solid #1c2128;
    display: flex; align-items: center; gap: 8px;
}

.side-pill {
    font-family: "Inter", sans-serif;
    font-size: 9px; font-weight: 700;
    padding: 3px 10px; border-radius: 4px;
    text-transform: uppercase; letter-spacing: 0.1em;
}
.side-pill.buy  { background: rgba(63,185,80,0.12);  color: #3fb950; border: 1px solid rgba(63,185,80,0.3); }
.side-pill.sell { background: rgba(248,81,73,0.12);  color: #f85149; border: 1px solid rgba(248,81,73,0.3); }

.order-panel-label {
    font-family: "Inter", sans-serif;
    font-size: 10px; color: #484f58;
    text-transform: uppercase; letter-spacing: 0.1em;
}

.order-rows { padding: 0 16px; }

.order-row {
    display: flex; justify-content: space-between; align-items: center;
    padding: 10px 0; border-bottom: 1px solid #161b22;
}
.order-row:last-child { border-bottom: none; }

.okey { font-family: "Inter", sans-serif; font-size: 11px; color: #484f58; }
.oval { font-family: "Inter", sans-serif; font-size: 12px; font-weight: 500; color: #c9d1d9; }
.oval.lg { font-size: 15px; font-weight: 700; color: #e6edf3; }

.notes-panel {
    background: #0d1117;
    border: 1px solid #1c2128;
    border-radius: 10px;
    padding: 14px 16px;
}

.note {
    display: flex; align-items: flex-start; gap: 8px;
    padding: 5px 0;
    font-family: "Inter", sans-serif;
    font-size: 11px; color: #484f58; line-height: 1.5;
}
.note::before { content: "›"; color: #21262d; flex-shrink: 0; }

section[data-testid="stSidebar"] {
    background-color: #0d1117 !important;
    border-right: 1px solid #1c2128;
}
section[data-testid="stSidebar"] * { color: #c9d1d9 !important; }

.sidebar-header {
    font-family: "Inter", sans-serif;
    font-size: 17px; font-weight: 800;
    color: #e6edf3 !important;
}

.sidebar-sub {
    font-family: "Inter", sans-serif;
    font-size: 10px; color: #484f58 !important;
    margin-top: 2px; margin-bottom: 1rem;
}

.stTextInput label, .stNumberInput label, .stSelectbox label {
    font-family: "Inter", sans-serif !important;
    font-size: 9px !important; font-weight: 500 !important;
    text-transform: uppercase !important; letter-spacing: 0.12em !important;
    color: #484f58 !important;
}

input[type="text"], input[type="number"],
.stTextInput input, .stNumberInput input {
    background-color: #161b22 !important;
    color: #e6edf3 !important;
    border: 1px solid #21262d !important;
    border-radius: 7px !important;
    font-family: "Inter", sans-serif !important;
    font-size: 13px !important;
}

.stSelectbox > div > div {
    background-color: #161b22 !important;
    border: 1px solid #21262d !important;
    border-radius: 7px !important;
    color: #e6edf3 !important;
    font-family: "Inter", sans-serif !important;
    font-size: 13px !important;
}

button[kind="primary"] {
    background: #238636 !important;
    color: #fff !important; border: none !important;
    border-radius: 8px !important; height: 48px !important;
    font-family: "Inter", sans-serif !important;
    font-size: 14px !important; font-weight: 700 !important;
    letter-spacing: 0.05em !important; text-transform: uppercase !important;
    transition: background 0.15s ease, transform 0.1s ease !important;
    box-shadow: 0 2px 10px rgba(35,134,54,0.3) !important;
}
button[kind="primary"]:hover {
    background: #2ea043 !important;
    box-shadow: 0 4px 18px rgba(35,134,54,0.45) !important;
    transform: translateY(-1px) !important;
}

.resp-card { border-radius: 10px; padding: 16px; margin-top: 1rem; border: 1px solid; }
.resp-card.ok  { background: rgba(63,185,80,0.05); border-color: rgba(63,185,80,0.25); }
.resp-card.err { background: rgba(248,81,73,0.05);  border-color: rgba(248,81,73,0.25); }

.resp-head {
    font-family: "Inter", sans-serif;
    font-size: 11px; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.12em; margin-bottom: 10px;
}
.resp-card.ok  .resp-head { color: #3fb950; }
.resp-card.err .resp-head { color: #f85149; }

.resp-row {
    display: flex; justify-content: space-between;
    padding: 5px 0; border-bottom: 1px solid rgba(255,255,255,0.04);
    font-family: "Inter", sans-serif; font-size: 12px;
}
.resp-row:last-child { border-bottom: none; }
.rk { color: #484f58; }
.rv { color: #c9d1d9; font-weight: 500; }
</style>
""", unsafe_allow_html=True)


def _get(endpoint: str, params: str = "") -> dict | list | None:
    url = f"{TESTNET_BASE}/{endpoint}?{params}"
    try:
        r = requests.get(url, timeout=5)
        r.raise_for_status()
        return r.json()
    except requests.RequestException as exc:
        logger.warning("Testnet fetch failed [%s]: %s", endpoint, exc)
        return None


@st.cache_data(ttl=5)
def get_price(symbol: str) -> float | None:
    data = _get("ticker/price", f"symbol={symbol}")
    if data and "price" in data:
        return float(data["price"])
    return None


@st.cache_data(ttl=10)
def get_ticker_24h(symbol: str) -> dict | None:
    return _get("ticker/24hr", f"symbol={symbol}")


@st.cache_data(ttl=30)
def get_klines(symbol: str, interval: str = "1m", limit: int = 60) -> list[float]:
    data = _get("klines", f"symbol={symbol}&interval={interval}&limit={limit}")
    return [float(candle[4]) for candle in data] if data else []


def metric_card(label: str, value: str, sub: str = "", color: str = "blue", value_color: str = "") -> str:
    vc = f" {value_color}" if value_color else ""
    sub_html = f'<div class="metric-sub">{sub}</div>' if sub else ""
    return f"""
    <div class="metric-card {color}">
        <div class="metric-label">{label}</div>
        <div class="metric-value{vc}">{value}</div>
        {sub_html}
    </div>"""


IFRAME_STYLES = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700&display=swap" rel="stylesheet">
<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { background: #0d1117; font-family: "Inter", sans-serif; padding: 0; }
.panel { border: 1px solid #1c2128; border-radius: 10px; overflow: hidden; }
.panel-head {
    padding: 10px 16px; border-bottom: 1px solid #1c2128;
    display: flex; align-items: center; gap: 8px;
    background: #0d1117;
}
.side-pill {
    font-size: 9px; font-weight: 700;
    padding: 3px 10px; border-radius: 4px;
    text-transform: uppercase; letter-spacing: 0.1em;
}
.buy  { background: rgba(63,185,80,0.12);  color: #3fb950; border: 1px solid rgba(63,185,80,0.3); }
.sell { background: rgba(248,81,73,0.12);  color: #f85149; border: 1px solid rgba(248,81,73,0.3); }
.panel-label { font-size: 10px; color: #484f58; text-transform: uppercase; letter-spacing: 0.1em; }
.rows { padding: 0 16px; background: #0d1117; }
.row {
    display: flex; justify-content: space-between; align-items: center;
    padding: 9px 0; border-bottom: 1px solid #161b22;
}
.row:last-child { border-bottom: none; }
.k { font-size: 11px; color: #484f58; }
.v { font-size: 12px; font-weight: 500; color: #c9d1d9; }
.v.lg { font-size: 15px; font-weight: 700; color: #e6edf3; }
.ok-card  { border-radius: 10px; padding: 14px 16px; background: rgba(63,185,80,0.05);  border: 1px solid rgba(63,185,80,0.25); }
.err-card { border-radius: 10px; padding: 14px 16px; background: rgba(248,81,73,0.05);  border: 1px solid rgba(248,81,73,0.25); }
.card-head { font-family: "Inter", sans-serif; font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.12em; margin-bottom: 10px; }
.ok-card  .card-head { color: #3fb950; }
.err-card .card-head { color: #f85149; }
.card-row { display: flex; justify-content: space-between; padding: 5px 0; border-bottom: 1px solid rgba(255,255,255,0.04); font-size: 12px; }
.card-row:last-child { border-bottom: none; }
.ck { color: #484f58; }
.cv { color: #c9d1d9; font-weight: 500; }
</style>
"""


def order_panel_html(symbol: str, side: str, order_type: str, qty: float,
                     market_price: float | None, limit_price: float | None) -> str:
    notional = qty * (limit_price or market_price or 0)
    limit_row = ""
    if order_type == "LIMIT" and limit_price:
        limit_row = f'<div class="row"><span class="k">Limit Price</span><span class="v">${limit_price:,.2f}</span></div>'
    return f"""
    {IFRAME_STYLES}
    <div class="panel">
        <div class="panel-head">
            <span class="side-pill {side.lower()}">{side}</span>
            <span class="panel-label">Order Preview</span>
        </div>
        <div class="rows">
            <div class="row"><span class="k">Symbol</span><span class="v">{symbol}</span></div>
            <div class="row"><span class="k">Type</span><span class="v">{order_type}</span></div>
            <div class="row"><span class="k">Quantity</span><span class="v">{qty:.4f} BTC</span></div>
            {limit_row}
            <div class="row"><span class="k">Notional ~</span><span class="v lg">${notional:,.2f}</span></div>
        </div>
    </div>"""


def response_html(resp: dict) -> str:
    return f"""
    {IFRAME_STYLES}
    <div class="ok-card">
        <div class="card-head">Order Confirmed</div>
        <div class="card-row"><span class="ck">Order ID</span><span class="cv">{resp.get("orderId", "—")}</span></div>
        <div class="card-row"><span class="ck">Status</span><span class="cv">{resp.get("status", "—")}</span></div>
        <div class="card-row"><span class="ck">Side</span><span class="cv">{resp.get("side", "—")}</span></div>
        <div class="card-row"><span class="ck">Avg Price</span><span class="cv">{resp.get("avgPrice", "—")}</span></div>
    </div>"""


if not API_KEY or not API_SECRET:
    st.error("⚠️ **API_KEY** or **API_SECRET** not found. Add them to your `.env` and restart.")
    st.stop()

with st.sidebar:
    st.markdown('<div class="sidebar-header">◈ Nexus</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-sub">Binance Futures · Testnet</div>', unsafe_allow_html=True)
    st.divider()
    symbol = st.text_input("Symbol", "BTCUSDT").upper().strip()
    side = st.selectbox("Side", ["BUY", "SELL"])
    order_type = st.selectbox("Order Type", ["MARKET", "LIMIT"])
    quantity = st.number_input("Quantity (BTC)", min_value=0.001, step=0.001, value=0.002, format="%.3f")
    limit_price: float | None = None
    if order_type == "LIMIT":
        limit_price = st.number_input("Limit Price (USDT)", min_value=1.0, value=50_000.0, step=100.0)

price = get_price(symbol)
ticker = get_ticker_24h(symbol)
klines = get_klines(symbol)

price_str = f"${price:,.2f}" if price else "—"
change_pct = float(ticker["priceChangePercent"]) if ticker and "priceChangePercent" in ticker else None
change_str = f"{change_pct:+.2f}%" if change_pct is not None else "—"
change_color = "green" if (change_pct or 0) >= 0 else "red"
volume_str = f"{float(ticker['volume']):,.0f}" if ticker and "volume" in ticker else "—"
high_str = f"${float(ticker['highPrice']):,.2f}" if ticker and "highPrice" in ticker else "—"

st.markdown('<div class="page-title">Trading Terminal <span>TESTNET</span></div>', unsafe_allow_html=True)

st.markdown(
    f"""
    <div class="metrics-strip">
        {metric_card(f"{symbol[:3]} / {symbol[3:]}", price_str, "Last Price", "blue")}
        {metric_card("24h Change", change_str, "", change_color, change_color)}
        {metric_card("24h High", high_str, "", "amber")}
        {metric_card("Volume", volume_str, "BTC", "blue")}
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="chart-wrap">
        <div class="chart-header">
            <span class="chart-title">Price · 1m</span>
            <span class="live-dot">Live</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if klines:
    st.line_chart(klines, height=180, use_container_width=True)
else:
    st.caption("⚠ Could not load price history.")

col1, col2 = st.columns([3, 2])

with col1:
    components.html(order_panel_html(symbol, side, order_type, quantity, price, limit_price), height=230)
    st.write("")
    submit = st.button("Place Order", use_container_width=True, type="primary")

with col2:
    st.markdown(
        """
        <div class="notes-panel">
            <div class="note">Min notional ≥ 100 USDT</div>
            <div class="note">Market — instant fill at best price</div>
            <div class="note">Limit — rests until price is reached</div>
            <div class="note">Testnet funds only — no real money</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

if submit:
    with st.spinner("Submitting order…"):
        try:
            validate_inputs(symbol, side, order_type, quantity, limit_price)
            resp = place_order(API_KEY, API_SECRET, symbol, side, order_type, quantity, limit_price)
            logger.info("Order placed: %s", resp)
            components.html(response_html(resp), height=150)
        except ValueError as exc:
            st.error(f"Validation error: {exc}")
        except Exception as exc:
            logger.exception("Order placement failed")
            components.html(
                IFRAME_STYLES +
                f'<div class="err-card"><div class="card-head">Order Failed</div>'
                f'<div class="card-row"><span class="ck">Error</span><span class="cv">{exc}</span></div></div>',
                height=110,
            )