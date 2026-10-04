import csv
import json
from pathlib import Path

from django.core.management.base import BaseCommand

from channel.models import Channel, ChannelUser
from user.models import User

DATA_DIR = Path("data_to_migrate")


def parse_users(path: Path) -> list[User]:
    seen_usernames: set[str] = set()
    users = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            username = row["username"]
            if username in seen_usernames:
                continue
            seen_usernames.add(username)
            data = json.loads(row["data"])
            solved = (
                data.get("submitStats", {})
                .get("acSubmissionNum", [{}])[0]
                .get("count", 0)
            )
            computed = data.get("computed", {})
            solved_cml = computed.get("problemsSolved", {}).get("cumulative", 0.0)
            users.append(
                User(
                    id=int(row["id"]),
                    username=username,
                    solved=solved,
                    solved_cml=solved_cml,
                )
            )
    return users


def parse_channels(path: Path) -> list[Channel]:
    seen_chat_ids: set[str] = set()
    channels = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            chat_id = row["chat_id"]
            if chat_id in seen_chat_ids:
                continue
            seen_chat_ids.add(chat_id)
            channels.append(
                Channel(
                    id=int(row["id"]),
                    chat_id=chat_id,
                )
            )
    return channels


def parse_channel_users(
    path: Path, user_lookup: dict[str, int], channel_ids: set[int]
) -> list[ChannelUser]:
    seen: set[tuple[int, int]] = set()
    relations = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            channel_id = int(row["channel_id"])
            if channel_id not in channel_ids:
                continue
            username = row["username"]
            user_id = user_lookup.get(username)
            if user_id is None:
                continue
            key = (channel_id, user_id)
            if key in seen:
                continue
            seen.add(key)
            relations.append(
                ChannelUser(
                    channel_id=channel_id,
                    user_id=user_id,
                )
            )
    return relations


class Command(BaseCommand):
    help = "Migrate data from data_to_migrate/ CSV files into Django models"

    def handle(self, *args, **options):
        users_path = DATA_DIR / "users.csv"
        channels_path = DATA_DIR / "channels.csv"
        channel_users_path = DATA_DIR / "channel_users.csv"

        CHUNK_SIZE = 500

        self.stdout.write("Migrating users...")
        users = parse_users(users_path)
        User.objects.all().delete()
        for i in range(0, len(users), CHUNK_SIZE):
            User.objects.bulk_create(users[i : i + CHUNK_SIZE])
        self.stdout.write(self.style.SUCCESS(f"  Created {len(users)} users"))

        self.stdout.write("Migrating channels...")
        channels = parse_channels(channels_path)
        Channel.objects.all().delete()
        for i in range(0, len(channels), CHUNK_SIZE):
            Channel.objects.bulk_create(channels[i : i + CHUNK_SIZE])
        self.stdout.write(
            self.style.SUCCESS(
                f"  Created {len(channels)} channels ({len(channels)} unique chat_ids)"
            )
        )

        self.stdout.write("Migrating channel-users...")
        user_lookup = dict(User.objects.values_list("username", "id"))
        channel_ids = set(Channel.objects.values_list("id", flat=True))
        relations = parse_channel_users(channel_users_path, user_lookup, channel_ids)
        ChannelUser.objects.all().delete()
        for i in range(0, len(relations), CHUNK_SIZE):
            ChannelUser.objects.bulk_create(relations[i : i + CHUNK_SIZE])
        self.stdout.write(
            self.style.SUCCESS(f"  Created {len(relations)} channel-user relations")
        )
