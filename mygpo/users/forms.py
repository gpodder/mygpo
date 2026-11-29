from django.contrib.auth.forms import (
    AuthenticationForm,
    PasswordChangeForm,
    PasswordResetForm,
    SetPasswordForm,
)

from mygpo.web.forms import ClassedFormMixin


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
        """
        return None


class ClassedPasswordResetForm(ClassedFormMixin, PasswordResetForm):
    def __init__(self, request=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.set_widget_class("email")


class ClassedSetPasswordForm(ClassedFormMixin, SetPasswordForm):
    def __init__(self, request=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.set_widget_class("new_password1", "new_password2")


class ClassedPasswordChangeForm(ClassedFormMixin, PasswordChangeForm):
    def __init__(self, request=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.set_widget_class("old_password", "new_password1", "new_password2")
