import logging
import os
from urllib.parse import urlencode

from django.shortcuts import render
from django.http import (
    FileResponse,
    HttpResponseRedirect,
    HttpResponseBadRequest,
    HttpResponseNotFound,
)
from django.contrib.auth import authenticate
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views import View
from django.urls import reverse

import requests
from oauth2client.client import FlowExchangeError

from mygpo.settings import ARCHIVE_ROOT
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


@never_cache
def download_archive(request):
    """download a user's archive.

    Requires the username and password to match the user's.
    A check for correct folder is done to prevent arbitrary file exfiltration in case of database corruption.
    It will only allow from within the ARCHIVE_ROOT (test will be adjusted later if necessary).
    """
    user = authenticate(
        username=request.POST.get("user"), password=request.POST.get("pwd")
    )

    if not user:
        return HttpResponseNotFound("Invalid user or password")

    if not user.is_active and user.profile.archive_path is not None:
        archive_path = os.path.abspath(os.path.normpath(user.profile.archive_path))
        if os.path.dirname(archive_path) == ARCHIVE_ROOT:
            return FileResponse(open(archive_path, "rb"), as_attachment=True)
        return HttpResponseBadRequest("Invalid archive path")

    return HttpResponseBadRequest("Invalid user state")
