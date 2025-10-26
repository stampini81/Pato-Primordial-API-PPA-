import os, time, yaml
from typing import Dict, Any
CFG_PATH = os.getenv("WEIGHTS_PATH", "config/pesos.yaml")
_last_mtime = 0.0
_cache: Dict[str, Any] = {}

def get_cfg() -> Dict[str, Any]:
    global _last_mtime, _cache
    try:
        mtime = os.path.getmtime(CFG_PATH)
    except FileNotFoundError:
        return _cache or {"weights":{"w1":0.25,"w2":0.2,"w3":0.3,"w4":0.15,"w5":0.1},
                          "value":{"base":10,"mut_multiplier":40,"power_multiplier":30},
                          "distance_norm_m":20000}
    if mtime != _last_mtime:
        with open(CFG_PATH, "r") as f:
            _cache = yaml.safe_load(f) or {}
        _last_mtime = mtime
    return _cache
