from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth_views

from .forms import (
    ClassedAuthenticationForm,
    ClassedPasswordChangeForm,
    ClassedPasswordResetForm,
    ClassedSetPasswordForm,
)
from .views import registration, settings, device, user
from mygpo import converters


urlpatterns = [
    path("register/", registration.RegistrationView.as_view(), name="register"),
    path(
        "registration_complete/",
        registration.TemplateView.as_view(
            template_name="registration/registration_complete.html"
        ),
        name="registration-complete",
    ),
    path("activate/<str:activation_key>", registration.ActivationView.as_view()),
    path(
        "registration/resend",
        registration.ResendActivationView.as_view(),
        name="resend-activation",
    ),
    path(
        "registration/resent",
        registration.ResentActivationView.as_view(),
        name="resent-activation",
    ),
    path("account/", settings.account, name="account"),
    path(
        "account/password",
        auth_views.PasswordChangeView.as_view(
            template_name="password_change.html",
            form_class=ClassedPasswordChangeForm,
            success_url=reverse_lazy("account"),
        ),
        name="change-password",
    ),
    path(
        "account/archive/<int:archive_id>",
        user.download_archive,
        name="user-download-archive",
    ),
    path(
        "account/archive", user.download_any_archive, name="user-download-any-archive"
    ),
    path("account/create_archive", user.create_archive, name="user-create-archive"),
    path("account/privacy", settings.privacy, name="privacy"),
    path("account/profile", settings.ProfileView.as_view(), name="profile"),
    path(
        "account/google/remove",
        settings.AccountRemoveGoogle.as_view(),
        name="account-google-remove",
    ),
    path(
        "account/privacy/default-public",
        settings.DefaultPrivacySettings.as_view(public=True),
        name="privacy_default_public",
    ),
    path(
        "account/privacy/default-private",
        settings.DefaultPrivacySettings.as_view(public=False),
        name="privacy_default_private",
    ),
    path(
        "account/privacy/<uuid:podcast_id>/public",
        settings.PodcastPrivacySettings.as_view(public=True),
        name="privacy_podcast_public",
    ),
    path(
        "account/privacy/<uuid:podcast_id>/private",
        settings.PodcastPrivacySettings.as_view(public=False),
        name="privacy_podcast_private",
    ),
    path("account/delete", settings.delete_account, name="delete-account"),
    path("devices/", device.overview, name="devices"),
    path("devices/create-device", device.create, name="device-create"),
    path("device/<client-uid:uid>.opml", device.opml, name="device-opml"),
    path("device/<client-uid:uid>", device.show, name="device"),
    path(
        "device/<client-uid:uid>/symbian.opml",
        device.symbian_opml,
        name="device-symbian-opml",
    ),
    path("device/<client-uid:uid>/sync", device.sync, name="device-sync"),
    path("device/<client-uid:uid>/unsync", device.unsync, name="device-unsync"),
    path("device/<client-uid:uid>/resync", device.resync, name="trigger-sync"),
    path("device/<client-uid:uid>/delete", device.delete, name="device-delete"),
    path(
        "device/<client-uid:uid>/remove",
        device.delete_permanently,
        name="device-delete-permanently",
    ),
    path("device/<client-uid:uid>/undelete", device.undelete, name="device-undelete"),
    path("device/<client-uid:uid>/edit", device.edit, name="device-edit"),
    path("device/<client-uid:uid>/update", device.update, name="device-update"),
    path(
        "device/<client-uid:uid>/upload-opml",
        device.upload_opml,
        name="device-upload-opml",
    ),
    path(
        "register/restore_password",
        auth_views.PasswordResetView.as_view(
            template_name="restore_password.html", form_class=ClassedPasswordResetForm
        ),
        name="restore-password",
    ),
    path(
        "register/restore_password/done",
        auth_views.PasswordResetDoneView.as_view(
            template_name="restore_password_sent.html"
        ),
        name="password_reset_done",
    ),
    path(
        "register/restore_password/confirm/<uidb64>/<token>",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="restore_password_confirm.html",
            form_class=ClassedSetPasswordForm,
        ),
        name="password_reset_confirm",
    ),
    path(
        "register/restore_password/complete",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="restore_password_complete.html"
        ),
        name="password_reset_complete",
    ),
    path(
        "login/",
        user.LoginArchivedView.as_view(
            template_name="login.html",
            authentication_form=ClassedAuthenticationForm,
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(next_page="home"), name="logout"),
    path("archived/", user.ArchivedView.as_view(), name="user-archived"),
    path("archived/reactivate", user.reactivate, name="user-reactivate"),
]
