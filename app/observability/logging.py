import json
import logging
import os

def logger():
    log = logging.getLogger("aster_row")
    if not log.handlers:
        h = logging.StreamHandler()
        h.setFormatter(logging.Formatter("%(message)s"))
        log.addHandler(h)
    log.setLevel(logging.INFO if os.getenv("DEBUG") == "1" else logging.WARNING)
    return log

def trace(log, event, **data):
    log.info(json.dumps({"event": event, **data}, default=str))
