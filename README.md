# Nexus - Binance Futures Testnet

A lightweight Python trading bot for placing Market and Limit orders on the Binance Futures Testnet (USDT-M), with a CLI and an optional Streamlit UI.

## Project Structure

```
trading_bot/
    bot/
        client.py           # API credential loading
        orders.py           # Order placement and signing
        validators.py       # Input validation
        logging_config.py   # Logging setup
    cli.py                  # CLI entry point
    app.py                  # Streamlit UI
    requirements.txt
```

## Setup

**1. Install dependencies**

```bash
python3 -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**2. Add API credentials**

Create a `.env` file in the project root:

```
API_KEY=your_testnet_api_key
API_SECRET=your_testnet_api_secret
```

Get credentials at https://testnet.binancefuture.com — log in with GitHub, go to API Key, and generate a pair.

## Usage

### CLI

```bash
python cli.py --symbol <SYMBOL> --side <BUY|SELL> --type <MARKET|LIMIT> --quantity <QTY> [--price <PRICE>]
```

**Examples**

```bash
# Market buy
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

# Limit sell
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 95000

# Market sell on ETHUSDT
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.1
```

**Sample output**

```
Order Request Summary
  Symbol     : BTCUSDT
  Side       : BUY
  Order Type : MARKET
  Quantity   : 0.01

Order Response
  Order ID      : 3987294821
  Status        : FILLED
  Executed Qty  : 0.01
  Avg Price     : 84,123.50 USDT

Order placed successfully.
```

### Streamlit UI

```bash
streamlit run app.py
```

Opens at `http://localhost:8501`.

## Logging

All requests and responses are logged to `bot.log` and printed to stdout.

```
2025-03-28 14:32:01 | INFO | bot.orders | Sending order request | url=... | params=...
2025-03-28 14:32:02 | INFO | bot.orders | Order placed successfully | orderId=... | status=FILLED
```

## Notes

- Targets the USDT-M Futures Testnet only (`https://testnet.binancefuture.com`).
- Minimum order notional is ~100 USDT; very small quantities may be rejected.
- All LIMIT orders use `timeInForce: GTC`.
- `recvWindow` is set to 5000 ms to handle minor clock drift.
- Never commit `.env` to version control.
