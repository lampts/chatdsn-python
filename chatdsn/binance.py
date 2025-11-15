"""Binance Futures API integration."""

import hashlib
import hmac
import logging
import time
from typing import Optional, List, Dict, Any
from urllib.parse import urlencode

logger = logging.getLogger(__name__)


class BinanceService:
    """Binance Futures API client."""

    def __init__(self, api_key: str, api_secret: str, testnet: bool = True):
        """Initialize Binance client."""
        self.api_key = api_key
        self.api_secret = api_secret

        # Set base URL based on testnet flag
        if testnet:
            self.base_url = "https://testnet.binancefuture.com"
        else:
            self.base_url = "https://fapi.binance.com"

        self.base_url = self.base_url.rstrip("/")

        # Import requests
        try:
            import requests
            self.requests = requests
        except ImportError:
            raise ImportError("requests library required. Install with: pip install requests")

        # Exchange info cache
        self._exchange_info: Optional[Dict] = None
        self._server_time_offset = 0

    def _get_server_time(self) -> int:
        """Get Binance server time."""
        try:
            response = self.requests.get(f"{self.base_url}/fapi/v1/time", timeout=5)
            response.raise_for_status()
            return response.json()["serverTime"]
        except Exception as e:
            logger.warning(f"Failed to get server time: {e}")
            return int(time.time() * 1000)

    def _sign_request(self, params: Dict[str, Any]) -> str:
        """Generate HMAC SHA256 signature."""
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        return signature

    def _request(self, method: str, endpoint: str, params: Optional[Dict] = None,
                 signed: bool = False) -> Optional[Dict]:
        """Make API request."""
        if params is None:
            params = {}

        url = f"{self.base_url}{endpoint}"
        headers = {"X-MBX-APIKEY": self.api_key}

        # Add timestamp for signed requests
        if signed:
            params["timestamp"] = int(time.time() * 1000) + self._server_time_offset
            params["signature"] = self._sign_request(params)

        try:
            if method == "GET":
                response = self.requests.get(url, params=params, headers=headers, timeout=10)
            elif method == "POST":
                response = self.requests.post(url, params=params, headers=headers, timeout=10)
            elif method == "DELETE":
                response = self.requests.delete(url, params=params, headers=headers, timeout=10)
            else:
                raise ValueError(f"Unsupported method: {method}")

            response.raise_for_status()
            return response.json()

        except self.requests.exceptions.HTTPError as e:
            logger.error(f"Binance API error: {e}, Response: {e.response.text if e.response else 'N/A'}")
            return None
        except Exception as e:
            logger.error(f"Request failed: {e}")
            return None

    def get_account_info(self) -> Optional[Dict]:
        """Get futures account information."""
        return self._request("GET", "/fapi/v2/account", signed=True)

    def get_balance(self) -> Optional[Dict]:
        """Get account balance."""
        account = self.get_account_info()
        if not account:
            return None

        return {
            "total_balance": float(account.get("totalWalletBalance", 0)),
            "available_balance": float(account.get("availableBalance", 0)),
        }

    def get_positions(self) -> List[Dict]:
        """Get all open positions."""
        data = self._request("GET", "/fapi/v2/positionRisk", signed=True)
        if not data:
            return []

        # Filter only positions with non-zero quantity
        positions = []
        for pos in data:
            qty = float(pos.get("positionAmt", 0))
            if qty != 0:
                positions.append({
                    "symbol": pos["symbol"],
                    "side": "LONG" if qty > 0 else "SHORT",
                    "quantity": abs(qty),
                    "entry_price": float(pos.get("entryPrice", 0)),
                    "unrealized_pnl": float(pos.get("unRealizedProfit", 0)),
                    "leverage": int(pos.get("leverage", 1)),
                })
        return positions

    def get_open_orders(self, symbol: Optional[str] = None) -> List[Dict]:
        """Get open orders."""
        params = {}
        if symbol:
            params["symbol"] = symbol

        data = self._request("GET", "/fapi/v1/openOrders", params, signed=True)
        if not data:
            return []

        return [{
            "order_id": order["orderId"],
            "symbol": order["symbol"],
            "side": order["side"],
            "type": order["type"],
            "price": float(order.get("price", 0)),
            "quantity": float(order["origQty"]),
            "stop_price": float(order.get("stopPrice", 0)),
        } for order in data]

    def set_leverage(self, symbol: str, leverage: int) -> bool:
        """Set leverage for a symbol."""
        params = {"symbol": symbol, "leverage": leverage}
        result = self._request("POST", "/fapi/v1/leverage", params, signed=True)
        return result is not None

    def set_margin_mode(self, symbol: str, margin_type: str) -> bool:
        """Set margin mode (ISOLATED or CROSSED)."""
        params = {"symbol": symbol, "marginType": margin_type}
        result = self._request("POST", "/fapi/v1/marginType", params, signed=True)
        # Note: API returns error if already in that mode, which is okay
        return True

    def get_symbol_precision(self, symbol: str) -> tuple[int, int]:
        """Get price and quantity precision for a symbol."""
        if not self._exchange_info:
            data = self._request("GET", "/fapi/v1/exchangeInfo")
            if data:
                self._exchange_info = data

        if not self._exchange_info:
            return 2, 3  # Defaults

        for s in self._exchange_info.get("symbols", []):
            if s["symbol"] == symbol:
                price_precision = s.get("pricePrecision", 2)
                qty_precision = s.get("quantityPrecision", 3)
                return price_precision, qty_precision

        return 2, 3

    def format_quantity(self, symbol: str, quantity: float) -> float:
        """Format quantity to symbol precision."""
        _, qty_precision = self.get_symbol_precision(symbol)
        return round(quantity, qty_precision)

    def format_price(self, symbol: str, price: float) -> float:
        """Format price to symbol precision."""
        price_precision, _ = self.get_symbol_precision(symbol)
        return round(price, price_precision)

    def place_market_order(self, symbol: str, side: str, quantity: float) -> Optional[Dict]:
        """Place a market order."""
        quantity = self.format_quantity(symbol, quantity)

        params = {
            "symbol": symbol,
            "side": side.upper(),  # BUY or SELL
            "type": "MARKET",
            "quantity": quantity,
        }

        logger.info(f"Placing market order: {side} {quantity} {symbol}")
        result = self._request("POST", "/fapi/v1/order", params, signed=True)

        if result:
            return {
                "order_id": result["orderId"],
                "symbol": result["symbol"],
                "side": result["side"],
                "quantity": float(result["origQty"]),
                "status": result["status"],
            }
        return None

    def place_limit_order(self, symbol: str, side: str, quantity: float,
                         price: float, reduce_only: bool = False) -> Optional[Dict]:
        """Place a limit order (for TP/SL)."""
        quantity = self.format_quantity(symbol, quantity)
        price = self.format_price(symbol, price)

        params = {
            "symbol": symbol,
            "side": side.upper(),
            "type": "LIMIT",
            "quantity": quantity,
            "price": price,
            "timeInForce": "GTC",
        }

        if reduce_only:
            params["reduceOnly"] = "true"

        logger.info(f"Placing limit order: {side} {quantity} {symbol} @ {price}")
        result = self._request("POST", "/fapi/v1/order", params, signed=True)

        if result:
            return {
                "order_id": result["orderId"],
                "symbol": result["symbol"],
                "side": result["side"],
                "quantity": float(result["origQty"]),
                "price": float(result["price"]),
                "status": result["status"],
            }
        return None

    def place_stop_market_order(self, symbol: str, side: str, quantity: float,
                                stop_price: float, reduce_only: bool = True) -> Optional[Dict]:
        """Place a stop-market order (for SL)."""
        quantity = self.format_quantity(symbol, quantity)
        stop_price = self.format_price(symbol, stop_price)

        params = {
            "symbol": symbol,
            "side": side.upper(),
            "type": "STOP_MARKET",
            "quantity": quantity,
            "stopPrice": stop_price,
        }

        if reduce_only:
            params["reduceOnly"] = "true"

        logger.info(f"Placing stop-market order: {side} {quantity} {symbol} @ stop {stop_price}")
        result = self._request("POST", "/fapi/v1/order", params, signed=True)

        if result:
            return {
                "order_id": result["orderId"],
                "symbol": result["symbol"],
                "side": result["side"],
                "quantity": float(result["origQty"]),
                "stop_price": float(result["stopPrice"]),
                "status": result["status"],
            }
        return None

    def cancel_order(self, symbol: str, order_id: int) -> bool:
        """Cancel an order."""
        params = {"symbol": symbol, "orderId": order_id}
        result = self._request("DELETE", "/fapi/v1/order", params, signed=True)
        return result is not None

    def cancel_all_orders(self, symbol: str) -> bool:
        """Cancel all open orders for a symbol."""
        params = {"symbol": symbol}
        result = self._request("DELETE", "/fapi/v1/allOpenOrders", params, signed=True)
        return result is not None

    def close_position(self, symbol: str) -> bool:
        """Close position by placing opposite market order."""
        positions = self.get_positions()
        for pos in positions:
            if pos["symbol"] == symbol:
                # Place opposite order
                side = "SELL" if pos["side"] == "LONG" else "BUY"
                quantity = pos["quantity"]

                result = self.place_market_order(symbol, side, quantity)
                return result is not None

        logger.warning(f"No position found for {symbol}")
        return False
