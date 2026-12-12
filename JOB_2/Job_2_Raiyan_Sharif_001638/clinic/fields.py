"""Custom form field and custom widget (Job 02, spec item 8)."""
import re

from django import forms
from django.core.exceptions import ValidationError


class PhoneInputWidget(forms.TextInput):
    """
    Custom widget: a Bootstrap input-group with a country-code prefix.

    Configuration options:
        prefix      - text shown before the input (default "+88")
        placeholder - placeholder text
        css_class   - CSS class for the <input>
    """
    template_name = "clinic/widgets/phone_input.html"

    def __init__(self, prefix="+88", placeholder="01XXXXXXXXX",
                 css_class="form-control", attrs=None):
        self.prefix = prefix
        base_attrs = {"class": css_class, "placeholder": placeholder,
                      "inputmode": "numeric", }
        if attrs:
            base_attrs.update(attrs)
        super().__init__(attrs=base_attrs)

    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
        context["widget"]["prefix"] = self.prefix
        return context


class PhoneNumberField(forms.CharField):
    """
    Custom field: a Bangladeshi mobile number (11 digits, starting 013-019).
    Accepts spaces, dashes and a leading +88 / 88 and normalises to 01XXXXXXXXX.
    """
    widget = PhoneInputWidget
    default_error_messages = {
        "invalid_phone": "Enter a valid mobile number like 01712345678.",
    }
    PATTERN = re.compile(r"^01[3-9]\d{8}$")

    def __init__(self, **kwargs):
        kwargs.setdefault("max_length", 14)
        kwargs.setdefault("help_text", "11-digit mobile number, e.g. 01712345678")
        super().__init__(**kwargs)

    def to_python(self, value):
        value = super().to_python(value)
        if not value:
            return value
        value = re.sub(r"[\s\-()]", "", value)
        if value.startswith("+88"):
            value = value[3:]
        elif value.startswith("88") and len(value) == 13:
            value = value[2:]
        return value

    def validate(self, value):
        super().validate(value)
        if value and not self.PATTERN.match(value):
            raise ValidationError(self.error_messages["invalid_phone"], code="invalid_phone")
