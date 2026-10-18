import logging
import os

from datetime import datetime, timedelta, UTC
from urllib.parse import urlencode

from django.shortcuts import render
from django.http import (
    FileResponse,
    HttpResponseRedirect,
    HttpResponseBadRequest,
    HttpResponseNotFound,
)
from django.contrib.auth.views import LoginView
from django.contrib.auth import authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views import View
from django.urls import reverse

import requests
from oauth2client.client import FlowExchangeError

from mygpo.settings import ARCHIVE_ROOT
from mygpo.users.models import UserArchive
from mygpo.users.tasks import generate_archive
from mygpo.users.views.registration import send_activation_email

logger = logging.getLogger(__name__)


class LoginArchivedView(LoginView):
    """View to login a user"""

    def form_valid(self, form):
        """redirects archived or inactive users"""
        # redirect target on successful login
        next_page = self.get_success_url()

        # redirect target on failed login
        login_page = "{page}?next={next_page}".format(
            page=reverse("login"), next_page=next_page
        )

        # the user has been found by the form already
        user = form.get_user()

        if not user.is_active:
            if user.profile.archived_date is not None:
                user_archived_page = "{page}?user={username}".format(
                    page=reverse("user-archived"), username=urlencode(user.username)
                )
                return HttpResponseRedirect(user_archived_page)
            else:
                send_activation_email(user, self.request)
                messages.error(
                    self.request,
                    _(
                        "Please activate your account first. "
                        "We have just re-sent your activation email"
                    ),
                )
                return HttpResponseRedirect(login_page)
        # will call login() and redirect
        return super().form_valid(form)


class ArchivedView(View):
    """View to login a user"""

    def get(self, request):
        """Shows the info page"""

        # Do not show this page for already-logged-in users
        username = request.GET.get("user", "")
        if request.user.is_authenticated:
            username = request.user.username

        return render(
            request,
            "user_archived.html",
            {"username": username},
        )


@login_required
@never_cache
def download_archive(request, *, archive_id):
    """download a user's archive."""
    try:
        archive = UserArchive.objects.filter(user=request.user, id=archive_id).get()
    except UserArchive.DoesNotExist:
        return HttpResponseNotFound("Invalid Archive id")

    if archive.path:
        archive_path = os.path.abspath(os.path.normpath(archive.path))
        if os.path.dirname(archive_path) == os.path.abspath(
            os.path.normpath(ARCHIVE_ROOT)
        ):
            return FileResponse(open(archive_path, "rb"), as_attachment=True)
        return HttpResponseBadRequest("Invalid archive path")

    return HttpResponseBadRequest("Invalid archive state")


@never_cache
def download_any_archive(request):
    """download an archived user's archive.

    Requires the username and password to match the user's.
    A check for correct folder is done to prevent arbitrary file exfiltration in case of database corruption.
    It will only allow from within the ARCHIVE_ROOT (test will be adjusted later if necessary).
    """
    user = authenticate(
        username=request.POST.get("user"), password=request.POST.get("pwd")
    )

    if not user:
        return HttpResponseNotFound("Invalid user or password")

    try:
        archive = UserArchive.objects.filter(user=user).first()
    except UserArchive.DoesNotExist:
        return HttpResponseNotFound("No archive for this user")

    if archive.path:
        archive_path = os.path.abspath(os.path.normpath(archive.path))
        if os.path.dirname(archive_path) == os.path.abspath(
            os.path.normpath(ARCHIVE_ROOT)
        ):
            return FileResponse(open(archive_path, "rb"), as_attachment=True)
        return HttpResponseBadRequest("Invalid archive path")

    return HttpResponseBadRequest("Invalid archive state")


@login_required
@never_cache
def create_archive(request):
    """download a user's archive.

    Requires the username and password to match the user's.
    A check for correct folder is done to prevent arbitrary file exfiltration in case of database corruption.
    It will only allow from within the ARCHIVE_ROOT (test will be adjusted later if necessary).
    """
    user = request.user

    existing_archives = user.userarchive_set.all()
    if existing_archives and (datetime.now(tz=UTC) - existing_archives[0].date) < timedelta(
        days=1
    ):
        messages.error(
            request,
            _(
                "An archive from less than 24 hours already exists."
                "Please refrain from generating archives too frequently."
            ),
        )
        return HttpResponseRedirect(reverse("account"))

    a = UserArchive(user=user, date=datetime.now(tz=UTC))
    a.save(force_insert=True)
    logger.debug(
        "Created archive for %s (%s) date %s", user.username, user.id, a.date)

    a.task_id = generate_archive.delay(a.id)
    a.save()
    messages.success(
        request,
        _("The archive is generating in the background..."),
    )
    return HttpResponseRedirect(reverse("account"))


@never_cache
def reactivate(request):
    """reactivate a user.

    Requires the username and password to match the user's.
    """
    user = authenticate(
        username=request.POST.get("user"), password=request.POST.get("pwd")
    )

    if not user:
        return HttpResponseNotFound("Invalid user or password")

    if user.is_active:
        messages.success(
            request,
            _("Your account already has been " "activated. Go ahead and log in."),
        )
        return HttpResponseRedirect(reverse("login"))
    if not user.is_active and user.profile.archive_path:
        user.profile.archive_path = ''
        user.profile.archived_date = None
        user.profile.save()
        if user.profile.activation_key is None:
            user.is_active = True
            user.save()
            messages.success(
                request,
                _("Your account has been reactivated. Go ahead and log in."),
            )
            return HttpResponseRedirect(reverse("login"))
    send_activation_email(user, request)
    messages.error(
        request,
        _(
            "Please activate your account first. "
            "We have just re-sent your activation email"
        ),
    )
    return HttpResponseRedirect(reverse("login"))
