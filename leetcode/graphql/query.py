import json

import requests

from leetcode.graphql.contexts import Context
from leetcode.graphql.error_handler import handle_errors


def query(context: Context):
    response = requests.post(
        url=context.link,
        data=json.dumps(context.query),
        headers=context.headers,
    )

    response.raise_for_status()
    json_data = response.json()

    if errors := json_data.get("errors"):
        handle_errors(errors)

    return response.json().get("data", {})
