import json

import requests

from leetcode.graphql.contexts import Context


def query(context: Context):
    response = requests.post(
        url=context.link,
        data=json.dumps(context.query),
        headers=context.headers,
    )

    response.raise_for_status()

    return response.json().get("data", {})
