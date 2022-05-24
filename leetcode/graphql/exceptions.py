class LeetcodeUserDoesNotExist(Exception):
    def __init__(self, message):
        self.message = message


class LeetcodeUnknownException(Exception):
    def __init__(self, message):
        self.message = message
