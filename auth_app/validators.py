import re
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class CustomPasswordValidator:
    def validate(self, password, user=None):
        if not re.search(r"\d", password):
            raise ValidationError(_("Password must contain at least 1 digit."))
        if not re.search(r"[A-Z]", password):
            raise ValidationError(
                _("Password must contain at least 1 uppercase letter.")
            )
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            raise ValidationError(
                _("Password must contain at least 1 special character.")
            )

    def get_help_text(self):
        return _(
            "Your password must contain at least 8 characters, 1 digit, 1 uppercase, and 1 special character."
        )
