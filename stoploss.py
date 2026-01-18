import time
import threading
import logging
from config import _client, _api_call
from boundary import _get_boundary_data
from position import _get_position_direction

logger = logging.getLogger("Stoploss")

_last_stoploss = None

def _orders(_stoploss, _side):
    global _last_stoploss
    if _client is None:
        return None

    _cancel_order = _api_call(_client.futures_cancel_all_open_orders, symbol="BTCUSDT")
    if _cancel_order is None:
        logger.error("Stoploss order cancellation failed, API error: side=%s stoploss=%s. (Stoploss:1)", _side, _stoploss)
        return None

    _order = _api_call(_client.futures_create_order, symbol="BTCUSDT", side=_side, type="STOP_MARKET", stopPrice=str(_stoploss), closePosition=True)

    if _order is None:
        logger.error("Stoploss order failed, API error: side=%s, stoploss=%s. (Stoploss:2)", _side, _stoploss)
        return None

    if _order.get("status") not in ("FILLED", "NEW"):
        logger.error("Stoploss order failed: side=%s, stoploss=%s, status=%s. (Stoploss:3)", _side, _stoploss, _order.get("status"))
        return None

    _last_stoploss = _stoploss
    logger.info("Stoploss order successful: side=%s, stoploss=%s, status=%s. (Stoploss:4)", _side, _stoploss, _order.get("status"))
    return

def _stoploss_loop():
    global _last_stoploss
    _last_position_direction = None
    _last_long_stoploss = None
    _last_short_stoploss = None

    while True:
        try:
            _lower_boundary = _get_boundary_data().get("_lower_boundary")
            _upper_boundary = _get_boundary_data().get("_upper_boundary")
            _boundary_direction = _get_boundary_data().get("_boundary_direction")
            
            if _boundary_direction not in ("UP", "DOWN") or (_lower_boundary is None and _upper_boundary is None):
                continue

            if _boundary_direction == "UP" and _lower_boundary is not None:
                _new_stoploss = _lower_boundary - 1000.1
                if _last_long_stoploss is None or _new_stoploss > _last_long_stoploss[0]:
                    _last_long_stoploss = (_new_stoploss, "SELL")

            elif _boundary_direction == "DOWN" and _upper_boundary is not None:
                _new_stoploss = _upper_boundary + 1000.1
                if _last_short_stoploss is None or _new_stoploss < _last_short_stoploss[0]:
                    _last_short_stoploss = (_new_stoploss, "BUY")

            _position_direction = _get_position_direction()

            if _last_position_direction != _position_direction:
                _last_position_direction = _position_direction
                _last_stoploss = None
        
            _stoploss, _side = (None, None)
            if _position_direction == "LONG" and _last_long_stoploss is not None:
                _stoploss, _side = _last_long_stoploss
            elif _position_direction == "SHORT" and _last_short_stoploss is not None:
                _stoploss, _side = _last_short_stoploss

            if _stoploss is None or _stoploss == _last_stoploss:
                continue

            _orders(_stoploss, _side)

        except Exception as e:
            logger.error("Stoploss loop error: %s. (SL:5)", e)

def _stoploss_thread_daemon():
    threading.Thread(target=_stoploss_loop, daemon=True, name="_stoploss_loop").start()
    logger.info("Stoploss thread daemon started. (SL:6)")
