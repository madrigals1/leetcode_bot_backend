def str_to_bool(value):
    if not value:
        return False

    return value.lower() in [
        "true",
        "1",
        "t",
        "y",
        "yes",
    ]
