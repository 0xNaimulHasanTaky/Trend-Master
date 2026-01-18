import time
import logging
from boundary import _boundary_thread_daemon
from position import _position_thread_daemon
from stoploss import _stoploss_thread_daemon
from trading import _trading_thread_daemon
from web import _web_thread_daemon

logger = logging.getLogger("Main")

def _thread_daemons():
    _boundary_thread_daemon()
    _position_thread_daemon()
    _stoploss_thread_daemon()
    _trading_thread_daemon()
    _web_thread_daemon()

def main():
    logger.info("Starting Trend Master. (Main:1)")
    try:
        _thread_daemons()
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("KeyboardInterrupt received, exiting gracefully. (Main:2)")
    except Exception as e:
        logger.error("Main loop error: %s. (Main:3)", e)

if __name__ == "__main__":
    main()
