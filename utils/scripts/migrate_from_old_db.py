import os
from datetime import datetime

import django
import pytz

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from channel import types
from channel.models import Channel, ChannelUser
from user.models import User


def convert_provider_to_type(provider_as_int):
    provider_map = {
        1: types.CHANNEL__PROVIDER__TELEGRAM,
        2: types.CHANNEL__PROVIDER__DISCORD,
        3: types.CHANNEL__PROVIDER__SLACK,
        4: types.CHANNEL__PROVIDER__MOCKBOT,
        5: types.CHANNEL__PROVIDER__RANDOM,
    }

    return provider_map[provider_as_int]


def convert_date(dayjs_date):
    if "+" in dayjs_date:
        dayjs_date = dayjs_date.split("+")[0]

    python_date = datetime.strptime(dayjs_date, "%Y-%m-%d %H:%M:%S.%f")
    return python_date.astimezone(tz=pytz.UTC)


def convert_csv_to_dict(filename):
    full_data = []
    columns = []
    line_number = 0

    with open(filename) as f:
        while line := f.readline():
            line = line.replace("\n", "")
            line = line.replace('"', "")
            if line_number == 0:
                columns = line.split(",")
            else:
                data_row_list = line.split(",")
                data_row_dict = {}

                for i in range(len(data_row_list)):
                    column = columns[i]
                    value = data_row_list[i]
                    data_row_dict[column] = value

                full_data.append(data_row_dict)

            line_number += 1

    return full_data


def migrate_channels():
    full_channel_data = convert_csv_to_dict("channels.csv")

    for channel_data in full_channel_data:
        id = channel_data["id"]

        _, is_created = Channel.objects.update_or_create(
            id=id,
            defaults={
                "chat_id": channel_data["chat_id"],
                "provider": convert_provider_to_type(int(channel_data["provider"])),
                "user_limit": int(channel_data["user_limit"]),
                "created_at": convert_date(channel_data["createdAt"]),
                "updated_at": convert_date(channel_data["updatedAt"]),
            },
        )

        if is_created:
            print(f"New channel with id={id} is created")
        else:
            print(f"Channel with id={id} is updated")


def migrate_users():
    full_user_data = convert_csv_to_dict("users.csv")

    for user_data in full_user_data:
        id = user_data["id"]

        _, is_created = User.objects.update_or_create(
            id=id,
            defaults={
                "username": user_data["username"],
                "data": {},
                # "created_at": convert_date(user_data["createdAt"]),
                # "updated_at": convert_date(user_data["updatedAt"]),
            },
        )

        if is_created:
            print(f"New user with id={id} is created")
        else:
            print(f"User with id={id} is updated")


def migrate_channel_users():
    full_cu_data = convert_csv_to_dict("channel_users.csv")

    for cu_data in full_cu_data:
        id = cu_data["id"]

        try:
            user = User.objects.get(username=cu_data["username"])
        except User.DoesNotExist:
            pass

        _, is_created = ChannelUser.objects.update_or_create(
            id=id,
            defaults={
                "channel_id": cu_data["channel_id"],
                "user_id": user.id,
                "created_at": convert_date(cu_data["createdAt"]),
                "updated_at": convert_date(cu_data["updatedAt"]),
            },
        )

        if is_created:
            print(f"New channel user with id={id} is created")
        else:
            print(f"Channel user with id={id} is updated")


def run():
    migrate_channels()
    migrate_users()
    migrate_channel_users()


if __name__ == "__main__":
    run()
