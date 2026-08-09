import logging

from django.core.management.base import BaseCommand
from django.db.models import Count
from django.db.models.functions import Lower

from channel.models import ChannelUser
from user.models import User, UserTrack

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = (
        "Find and resolve case-insensitive username duplicates. "
        "Optionally keep only the lowercase version and delete the rest."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--delete",
            action="store_true",
            help="Keep the lowercase username, delete other case variants.",
        )

    def handle(self, *args, **options):
        # Group users by their lowercased username and count how many
        # share the same lowercase form. Only groups with more than one
        # member are true duplicates.
        duplicates = (
            User.objects.values(lowercased=Lower("username"))
            .annotate(count=Count("id"))
            .filter(count__gt=1)
            .order_by("lowercased")
        )

        if not duplicates:
            self.stdout.write(self.style.SUCCESS("No duplicate usernames found."))
            return

        for group in duplicates:
            # Retrieve all users in this duplicate group (e.g. "nurback" and "Nurback")
            lowercased = group["lowercased"]
            users = User.objects.filter(username__iexact=lowercased).order_by("id")

            self.stdout.write(self.style.WARNING(f"Group: {lowercased}"))
            for user in users:
                self.stdout.write(f"  id={user.id}  username={user.username}")

            # Also look for ChannelUser entries that reference these duplicate users,
            # so the admin knows the downstream impact before deleting.
            channel_users = ChannelUser.objects.filter(
                user__username__iexact=lowercased
            ).select_related("user", "channel")
            for cu in channel_users:
                self.stdout.write(
                    f"  channel_user: id={cu.id}  channel={cu.channel.chat_id}  username={cu.user.username}"
                )

            if options["delete"]:
                # Prefer the exact lowercase username as the survivor.
                # Fallback to the first user if no exact lowercase match exists.
                keeper = users.filter(username__exact=lowercased).first()
                if keeper is None:
                    keeper = users.first()

                to_delete = users.exclude(id=keeper.id)

                # Re-point UserTrack records that referenced the doomed username
                # so they follow the surviving lowercase username.
                for doomed in to_delete:
                    UserTrack.objects.filter(leetcode_username=doomed.username).update(
                        leetcode_username=keeper.username
                    )
                    self.stdout.write(
                        self.style.NOTICE(
                            f"  Updated UserTrack records: {doomed.username} -> {keeper.username}"
                        )
                    )

                count = to_delete.count()
                to_delete.delete()
                self.stdout.write(
                    self.style.SUCCESS(
                        f"  Kept {keeper.username} (id={keeper.id}), deleted {count} duplicate(s)."
                    )
                )
