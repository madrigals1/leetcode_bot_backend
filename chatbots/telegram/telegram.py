from typing import Any, Dict

import requests


class Telegram:
    @staticmethod
    def send(method: str, data: Dict[str, Any], token: str) -> Dict[str, Any]:
        url = f"https://api.telegram.org/bot{token}/{method}"

        response = requests.post(url, data)
        response.raise_for_status()

        return response.json()

    @staticmethod
    def send_message(data: Dict[str, Any], token: str) -> Dict[str, Any]:
        return Telegram.send("sendMessage", data, token)
