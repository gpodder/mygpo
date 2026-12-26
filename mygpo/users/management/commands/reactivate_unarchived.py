import tempfile
from datetime import UTC, datetime

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q

from mygpo.utils import timed

from . import archive


class Command(BaseCommand):
    """
    Reactivate any user that is
     1. inactive and not archived
     2. has no activation_key
     3. has at least one client
    """

    def add_arguments(self, parser):
        parser.add_argument("--pretend", type=bool, default=False)

    @timed
    def handle(
        self,
        *args,
        pretend,
        **options,
    ):

        User = get_user_model()
        for user in User.objects.filter(
            is_active=False,
            profile__archived_date__isnull=True,
            profile__activation_key__isnull=True,
            client__isnull=True,
            subscription__isnull=True,
        ).distinct():
            if user.date_joined < datetime(2026, 1, 1, tzinfo=UTC):
                print(
                    f"DELETE {user.username} {user.date_joined} no client no subscription"
                )
                if not pretend:
                    with transaction.atomic():
                        user.delete()
        for user in User.objects.filter(
            Q(client__isnull=False) | Q(subscription__isnull=False),
            is_active=False,
            profile__archived_date__isnull=True,
            profile__activation_key__isnull=True,
        ).distinct():
            max_history = (
                user.historyentry_set.first().timestamp
                if user.historyentry_set.exists()
                else None
            )
            max_episode_history = (
                user.episodehistoryentry_set.first().timestamp
                if user.episodehistoryentry_set.exists()
                else None
            )
            max_d = max(
                [
                    x
                    for x in (max_history, max_episode_history, user.date_joined)
                    if x is not None
                ]
            )
            if max_d < datetime(2026, 1, 1, tzinfo=UTC):
                print(f"ARCHIVE {user.username} {max_d} {user.client_set.first().name}")
                if not pretend:
                    with tempfile.TemporaryDirectory() as d, transaction.atomic():
                        a = archive.Command()
                        a.handle(
                            username_or_id=user.id,
                            is_username=False,
                            output_dir=d,
                            keep_output_dir=False,
                            and_delete=True,
                        )
            else:
                print(
                    f"REACTIVATE {user.username} {max_d} {user.client_set.first().name}"
                )
                if not pretend:
                    with transaction.atomic():
                        user.is_active = False
                        user.save()
        # for user in User.objects.filter(Q(client__isnull=False) | Q(subscription__isnull=False), profile__archived_date__isnull=True, profile__activation_key__isnull=True).distinct():
        #   max_history = user.historyentry_set.first().timestamp if user.historyentry_set.exists() else None
        #   max_episode_history = user.episodehistoryentry_set.first().timestamp if user.episodehistoryentry_set.exists() else None
        #   max_d = max([x for x in (max_history, max_episode_history, user.date_joined) if x is not None])
        #   if max_d < datetime(2026, 1, 1, tzinfo=timezone.utc):
        #       print(f"ARCHIVE {user.username} {max_d} {user.client_set.first().name}")
