import unicodedata

from django.contrib.auth import get_user_model
from django.contrib.auth.forms import (
    AuthenticationForm,
    PasswordChangeForm,
    PasswordResetForm,
    SetPasswordForm,
)
from django.db.models import Q

from mygpo.web.forms import ClassedFormMixin

UserModel = get_user_model()


def _unicode_ci_compare(s1, s2):
    """
    Perform case-insensitive comparison of two identifiers, using the
    recommended algorithm from Unicode Technical Report 36, section
    2.11.2(B)(2).
    """
    return (
        unicodedata.normalize("NFKC", s1).casefold()
        == unicodedata.normalize("NFKC", s2).casefold()
    )


class ClassedAuthenticationForm(ClassedFormMixin, AuthenticationForm):
    def __init__(self, request=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.set_widget_class("username", "password")

    def confirm_login_allowed(self, user):
        """
        Controls whether the given User may log in. This is a policy setting,
        independent of end-user authentication. This default behavior is to
        allow login by active users, and reject login by inactive users.

        If the given user cannot log in, this method should raise a
        ``ValidationError``.

        If the given user may log in, this method should return None.
        Here we allow inactive users.
        """
        return


class ClassedPasswordResetForm(ClassedFormMixin, PasswordResetForm):
    def __init__(self, request=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.set_widget_class("email")

    def get_users(self, email):
        """Let archived users reset their password"""
        active_users = UserModel._default_manager.filter(
            Q(is_active=True) | Q(profile__archived_date__isnull=False),
            email__iexact=email,
        )
        return (
            u
            for u in active_users
            if u.has_usable_password() and _unicode_ci_compare(email, u.email)
        )


class ClassedSetPasswordForm(ClassedFormMixin, SetPasswordForm):
    def __init__(self, request=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.set_widget_class("new_password1", "new_password2")


class ClassedPasswordChangeForm(ClassedFormMixin, PasswordChangeForm):
    def __init__(self, request=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.set_widget_class("old_password", "new_password1", "new_password2")
