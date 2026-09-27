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


def split_list(value: str) -> List[str]:
    """Comma-separated value -> list, dropping blanks and stray whitespace.

    Plain .split(",") would turn an empty value into [""], which for
    settings like CSRF_TRUSTED_ORIGINS would whitelist a literal empty
    Origin header.
    """
    return only_truthy([item.strip() for item in value.split(",")])
