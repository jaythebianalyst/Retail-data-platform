
import time
from functools import wraps

from src.logger import get_logger


logger = get_logger()


def retry_operation(max_attempts=3, delay=5):

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            for attempt in range(1, max_attempts + 1):

                try:
                    return func(*args, **kwargs)

                except Exception:

                    logger.exception(
                        "Attempt %s of %s failed for %s",
                        attempt,
                        max_attempts,
                        func.__name__
                    )

                    if attempt < max_attempts:
                        logger.info(
                            "Retrying in %s seconds...",
                            delay
                        )
                        time.sleep(delay)

            raise RuntimeError(
                f"{func.__name__} failed after {max_attempts} attempts"
            )

        return wrapper

    return decorator
