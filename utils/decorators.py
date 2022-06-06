from datetime import datetime
from functools import wraps


def timelogger(name="action"):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            ts = datetime.now()
            print(f">>> {name} started at {ts}")

            result = func(*args, **kwargs)

            te = datetime.now()
            time_elapsed = (te - ts).total_seconds()

            print(f">>> {name} took {round(time_elapsed, 2)} seconds")

            return result

        return wrapper

    return decorator
