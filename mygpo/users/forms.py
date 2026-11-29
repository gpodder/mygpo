from django.contrib.auth.forms import (
    AuthenticationForm,
    PasswordChangeForm,
    PasswordResetForm,
    SetPasswordForm,
)


class ClassedAuthenticationForm(AuthenticationForm):
    def __init__(self, request=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs["class"] = "form-control"
        self.fields["password"].widget.attrs["class"] = "form-control"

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


class ClassedPasswordResetForm(PasswordResetForm):
    def __init__(self, request=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].widget.attrs["class"] = "form-control"


class ClassedSetPasswordForm(SetPasswordForm):
    def __init__(self, request=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in ("new_password1", "new_password2"):
            self.fields[f].widget.attrs["class"] = "form-control"


class ClassedPasswordChangeForm(PasswordChangeForm):
    def __init__(self, request=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in ("old_password", "new_password1", "new_password2"):
            self.fields[f].widget.attrs["class"] = "form-control"
