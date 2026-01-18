import math
import websocket
import requests
import threading
import time
import logging
import json

logger = logging.getLogger("Boundry")
logging.getLogger("websocket").setLevel(logging.CRITICAL)

WEBSOCKET_URL = "wss://fstream.binance.com/ws/btcusdt@trade"
REST_API_URL = "https://fapi.binance.com/fapi/v2/ticker/price?symbol=BTCUSDT"
MIN_VALID_PRICE = 10000
MAX_VALID_PRICE = 300000

_last_upper_boundary = None
_last_lower_boundary = None
_last_boundary_direction = None

_boundary_data = {
    "_upper_boundary": None,
    "_lower_boundary": None,
    "_boundary_direction": None
}

def _update_boundary_data(_last_upper_boundary, _last_lower_boundary, _last_boundary_direction):
    _boundary_data.update({
        "_upper_boundary": _last_upper_boundary,
        "_lower_boundary": _last_lower_boundary,
        "_boundary_direction": _last_boundary_direction
    })
    logger.info("Data ~ upper boundary: %s, lower boundary: %s, boundary direction: %s. (Boundry:1)", _last_upper_boundary, _last_lower_boundary, _last_boundary_direction)

def _get_boundary_data():
    return _boundary_data.copy()

def _calculate_boundaries(_price):
    _lower_boundary = math.floor(_price / 1000) * 1000
    _upper_boundary = _lower_boundary + 1000
    return _upper_boundary, _lower_boundary

def _update_boundaries(_price):
    global _last_upper_boundary, _last_lower_boundary, _last_boundary_direction

    _upper_boundary, _lower_boundary = _calculate_boundaries(_price)

    if _last_upper_boundary is None or _last_lower_boundary is None:
        _last_upper_boundary, _last_lower_boundary = _upper_boundary, _lower_boundary
        _update_boundary_data(_last_upper_boundary, _last_lower_boundary, _last_boundary_direction)
        return

    if _upper_boundary > _last_upper_boundary:
        _boundary_direction = "UP"
    elif _upper_boundary < _last_upper_boundary:
        _boundary_direction = "DOWN"
    else:
        _boundary_direction = _last_boundary_direction

    if _upper_boundary == _last_upper_boundary and _lower_boundary == _last_lower_boundary and _boundary_direction == _last_boundary_direction:
        return
    _last_upper_boundary, _last_lower_boundary, _last_boundary_direction = _upper_boundary, _lower_boundary, _boundary_direction
    _update_boundary_data(_last_upper_boundary, _last_lower_boundary, _last_boundary_direction)

def _rest():
    try:
        _response = requests.get(REST_API_URL, timeout=1)
        _response.raise_for_status()
        _data = _response.json()
        _price = float(_data.get("price", 0))
        if MIN_VALID_PRICE <= _price <= MAX_VALID_PRICE:
            _update_boundaries(_price)
    except Exception as e:
        logger.error("Rest error: %s. (Boundry:2)", e)

def _rest_loop():
    while True:
        try:
            _rest()
        except Exception as e:
            logger.error("Rest loop error: %s. (Boundry:3)", e)

def _on_message(_websocket, _message):
    try:
        _data = json.loads(_message)
        _price = float(_data.get("p"))
        if MIN_VALID_PRICE <= _price <= MAX_VALID_PRICE:
            _update_boundaries(_price)
    except Exception as e:
        logger.error("Websocket message error: %s. (Boundry:4)", e)

def _on_error(_websocket, error):
    logger.error("Websocket error: %s. (Boundry:5)", error)

def _on_close(_websocket, close_status_code, close_msg):
    logger.error("Websocket closed: code=%s, msg=%s. (Boundry:6)", close_status_code, close_msg)

def _on_open(_websocket):
    logger.info("Websocket connected. (Boundry:7)")

def _websocket():
    while True:
        try:
            _websocket = websocket.WebSocketApp(WEBSOCKET_URL, on_message=_on_message, on_error=_on_error, on_close=_on_close, on_open=_on_open)
            _websocket.run_forever()
        except Exception as e:
            logger.error("Websocket loop error: %s. (Boundry:8)", e)

def _boundary_thread_daemon():
    threading.Thread(target=_websocket, daemon=True, name="_websocket").start()
    threading.Thread(target=_rest_loop, daemon=True, name="_rest_loop").start()
    logger.info("Boundary thread daemon started. (Boundry:9)")
