from typing import Any, List


def str_to_bool(value: str) -> bool:
    if not value:
        return False

    return value.lower() in [
        "true",
        "1",
        "t",
        "y",
        "yes",
    ]


def only_truthy(arr: List[Any]) -> List[Any]:
    new_arr = []

    for elem in arr:
        if elem:
            new_arr.append(elem)

    return new_arr
