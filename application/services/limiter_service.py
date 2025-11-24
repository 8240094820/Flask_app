from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from application.conf.config import get_config

CONFIG = get_config()

limiter: Limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=CONFIG.RATE_LIMIT_STORAGE_URI,
    default_limits=CONFIG.RATE_LIMITS
)