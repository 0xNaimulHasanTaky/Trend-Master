import time
import threading
import logging
from config import _client, _api_call, _quantity
from position import _get_position_direction
from boundary import _get_boundary_data

logger = logging.getLogger("Trading")

_last_position_direction = None

def _init_last_position_direction():
    global _last_position_direction
    logger.info("Last position direction initializing. (Trading:1)")
    while True:
        _position_direction = _get_position_direction()

        if _position_direction is None:
            continue

        elif _position_direction in ("LONG", "SHORT"):
            _last_position_direction = _position_direction
            logger.info("Last position direction: %s. (Trading:2)", _position_direction)
            return

        elif _position_direction == "NONE":
            logger.info("Last position direction: %s, boundary direction will replace. (Trading:3)", _position_direction)
            while True:
                _boundary_direction = _get_boundary_data().get("_boundary_direction")

                if _boundary_direction is None:
                    continue

                elif _boundary_direction == "UP":
                    _last_position_direction = "SHORT"

                elif _boundary_direction == "DOWN":
                    _last_position_direction = "LONG"

                logger.info("Last position direction: %s, replaced by boundary direction: %s. (Trading:4)", _last_position_direction, _boundary_direction)
                return

def _update_last_position_direction():
    global _last_position_direction
    logger.info("Last position direction updating. (Trading:5)")
    while True:
        _position_direction = _get_position_direction()

        if _position_direction == "NONE":
            continue

        elif _position_direction in ("LONG", "SHORT"):
            logger.info("Last position direction updated from %s to %s. (Trading:6)", _last_position_direction, _position_direction)
            _last_position_direction = _position_direction
            return

def _orders(_side, _quantity):
    if _client is None:
        return None

    _order = _api_call(
        _client.futures_create_order, symbol="BTCUSDT", side=_side, type="MARKET", quantity=_quantity)

    if _order is None:
        logger.error("Order failed, API error: side=%s, quantity=%s. (Trading:7)", _side, _quantity)
        return None

    if _order.get("status") not in ("FILLED", "NEW"):
        logger.error("Order failed: side=%s, quantity=%s, status=%s. (Trading:8)", _side, _quantity, _order.get("status"))
        return None

    logger.info("Order successful: side=%s, quantity=%s, status=%s. (Trading:9)", _side, _quantity, _order.get("status"))
    _update_last_position_direction()
    logger.info("Last position direction update complete. (Trading:10)")
    return

def _buy_order():
    return _orders("BUY", _quantity)

def _sell_order():
    return _orders("SELL", _quantity)

def _trading():
    _init_last_position_direction()
    logger.info("Last position direction initialization complete. (Trading:11)")
    while True:
        try:
            _position_direction = _get_position_direction()

            if _position_direction == "NONE":
                if _last_position_direction == "LONG":
                    _sell_order()
                elif _last_position_direction == "SHORT":
                    _buy_order()

        except Exception as e:
            logger.error("Trading loop error: %s. (Trading:12)", e)

def _trading_thread_daemon():
    threading.Thread(target=_trading, daemon=True, name="_trading").start()
    logger.info("Trading thread daemon started. (Trading:13)")
