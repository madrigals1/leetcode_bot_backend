from chatbots.telegram import Telegram
from contest.services import get_closest_contest_notifications
from utils.decorators import timelogger


@timelogger("Notify Contests")
def notify_nearest_contests():
    contest_notifications = get_closest_contest_notifications(
        nearest_x_minutes=15, is_notified=False
    )

    for notification in contest_notifications:
        channel = notification.subscription.channel
        contest = notification.contest

        text = f"{contest.name} at {contest.start_time}"

        try:
            Telegram.send(
                method="sendMessage",
                data={"chat_id": channel.chat_id, "text": text},
                token="str",
            )
        except Exception as e:
            print(e)
            continue

        notification.is_notified = True
        notification.save()
