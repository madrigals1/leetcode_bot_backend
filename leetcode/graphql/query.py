import json

import requests

from config import constants
from leetcode.graphql.contexts import Context
from leetcode.graphql.error_handler import handle_errors
from leetcode.graphql.exceptions import LeetcodeUnknownException


def _operation_name(context: Context) -> str:
    return context.query.get("operationName") or "unnamed"


def query(context: Context):
    try:
        response = requests.post(
            url=context.link,
            data=json.dumps(context.query),
            headers=context.headers,
            timeout=constants.HTTP_REQUEST_TIMEOUT,
        )

        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise LeetcodeUnknownException(f"[{_operation_name(context)}] {str(e)}") from e

    json_data = response.json()

    if errors := json_data.get("errors"):
        handle_errors(errors)

    return response.json().get("data", {})
