from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _


class CustomMinimumLengthValidator:
    """Require a minimum password length (default 8)."""

    def __init__(self, min_length=8):
        self.min_length = int(min_length)

    def validate(self, password, user=None):
        if len(password) < self.min_length:
            raise ValidationError(
                _(f"This password must contain at least {self.min_length} characters."),
                code='password_too_short',
            )

    def get_help_text(self):
        return _(f"Your password must contain at least {self.min_length} characters.")


class UppercaseLetterValidator:
    """Require the password to contain at least one uppercase letter."""

    def validate(self, password, user=None):
        if not any(c.isupper() for c in password):
            raise ValidationError(
                _("This password must contain at least one uppercase letter."),
                code='password_no_upper',
            )

    def get_help_text(self):
        return _("Your password must contain at least one uppercase letter.")
