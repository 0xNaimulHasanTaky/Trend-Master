import os
import time
import logging
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException

_api_key = os.getenv("API_KEY")
_api_secret = os.getenv("API_SECRET")
_max_loss_per_trade = int(os.getenv("MAX_LOSS_PER_TRADE"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger("Config")

_quantity = _max_loss_per_trade / 1000

try:
    _client = Client(_api_key, _api_secret, requests_params={"timeout": 30})
    logger.info("Client Initialized. (Config:1)")
except Exception as e:
    _client = None
    logger.error("Client Initialization failed: %s. (Config:2)", e)

def _api_call(func, *args, **kwargs):
    try:
        return func(*args, **kwargs)
    except (BinanceAPIException, BinanceOrderException) as e:
        logger.error("API error: %s. (Config:3)", e)
        return None
    except Exception as e:
        logger.error("API calling error: %s. (Config:4)", e)
        return None
