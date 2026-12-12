from datetime import date

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction

from .fields import PhoneInputWidget, PhoneNumberField
from .models import AppointmentRequest, Doctor, PatientProfile

User = get_user_model()


class BootstrapMixin:
    """Adds Bootstrap classes to every field that has no class yet."""

    def apply_bootstrap(self):
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, PhoneInputWidget):
                continue
            css = widget.attrs.get("class", "")
            if isinstance(widget, forms.CheckboxInput):
                default = "form-check-input"
            elif isinstance(widget, forms.Select):
                default = "form-select"
            else:
                default = "form-control"
            if default not in css:
                widget.attrs["class"] = f"{css} {default}".strip()


# ---------------------------------------------------------------------------
# 1) Registration form written from scratch (forms.Form, not a ModelForm)
# ---------------------------------------------------------------------------
class PatientRegistrationForm(BootstrapMixin, forms.Form):
    username = forms.CharField(max_length=150)
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150, required=False)
    email = forms.EmailField()
    phone = PhoneNumberField()                      # custom field + custom widget
    address = forms.CharField(widget=forms.Textarea(attrs={"rows": 2}))
    password1 = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        """Initialise labels, help texts, initial values and CSS classes."""
        super().__init__(*args, **kwargs)
        labels = {
            "username": "Username", "first_name": "First name", "last_name": "Last name",
            "email": "Email address", "phone": "Mobile number", "address": "Address",
            "password1": "Password", "password2": "Confirm password",
        }
        help_texts = {
            "username": "Letters, digits and @/./+/-/_ only.",
            "email": "We will send appointment updates here.",
            "password1": "At least 8 characters, not entirely numeric.",
            "password2": "Enter the same password again.",
        }
        for name, label in labels.items():
            self.fields[name].label = label
        for name, text in help_texts.items():
            self.fields[name].help_text = text
        self.fields["address"].initial = "Dhaka, Bangladesh"
        self.fields["username"].widget.attrs.update({"autofocus": True, "placeholder": "e.g. rahim1021"})
        self.fields["email"].widget.attrs["placeholder"] = "name@example.com"
        self.apply_bootstrap()

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("This username is already taken.")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get("password1"), cleaned.get("password2")
        if p1 and p2 and p1 != p2:
            self.add_error("password2", "The two passwords do not match.")
        elif p1:
            try:
                validate_password(p1)
            except forms.ValidationError as e:
                self.add_error("password1", e)
        return cleaned

    @transaction.atomic
    def save(self, is_active=True):
        data = self.cleaned_data
        user = User.objects.create_user(
            username=data["username"], email=data["email"], password=data["password1"],
            first_name=data["first_name"], last_name=data.get("last_name", ""),
            is_active=is_active,
        )
        PatientProfile.objects.create(user=user, phone=data["phone"], address=data["address"])
        return user


# ---------------------------------------------------------------------------
# 2) Partial form: the patient may update only phone and address
# ---------------------------------------------------------------------------
class PatientProfileUpdateForm(BootstrapMixin, forms.ModelForm):
    phone = PhoneNumberField(widget=PhoneInputWidget(prefix="+88"))

    class Meta:
        model = PatientProfile
        fields = ["phone", "address"]
        widgets = {"address": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


# ---------------------------------------------------------------------------
# 3) Model form: request an appointment
# ---------------------------------------------------------------------------
class AppointmentRequestForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = AppointmentRequest
        fields = ["doctor", "appointment_date", "problem"]
        widgets = {
            "appointment_date": forms.DateInput(attrs={"type": "date"}),
            "problem": forms.Textarea(attrs={"rows": 3, "placeholder": "Describe your problem"}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        self.patient = patient
        super().__init__(*args, **kwargs)
        self.fields["doctor"].queryset = Doctor.available.select_related("department")
        self.fields["appointment_date"].widget.attrs["min"] = date.today().isoformat()
        self.apply_bootstrap()

    def clean_appointment_date(self):
        d = self.cleaned_data["appointment_date"]
        if d < date.today():
            raise forms.ValidationError("The appointment date cannot be in the past.")
        return d

    def clean(self):
        cleaned = super().clean()
        doctor, day = cleaned.get("doctor"), cleaned.get("appointment_date")
        if self.patient and doctor and day:
            exists = AppointmentRequest.objects.filter(
                patient=self.patient, doctor=doctor, appointment_date=day
            ).exclude(pk=self.instance.pk).exists()
            if exists:
                raise forms.ValidationError(
                    "You already requested an appointment with this doctor on this date."
                )
        return cleaned

    def save(self, commit=True):
        obj = super().save(commit=False)
        if self.patient:
            obj.patient = self.patient
        if commit:
            obj.save()
        return obj


# ---------------------------------------------------------------------------
# 4) Model form: add / edit a doctor (built-in widgets customised)
# ---------------------------------------------------------------------------
class DoctorForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ["name", "department", "specialization", "joining_date",
                  "consultation_fee", "is_available"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Dr. Full Name"}),
            "department": forms.Select(attrs={"class": "form-select"}),
            "specialization": forms.RadioSelect(attrs={"class": "form-check-input"}),
            "joining_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "consultation_fee": forms.NumberInput(attrs={"min": "0", "step": "50"}),
            "is_available": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        labels = {"consultation_fee": "Consultation fee (Tk)"}
        help_texts = {"is_available": "Tick if the doctor is taking patients now."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()
        # RadioSelect is a ChoiceWidget, so undo the form-select added above
        self.fields["specialization"].widget.attrs["class"] = "form-check-input"

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if not name.lower().startswith("dr."):
            name = f"Dr. {name}"
        return name

    def clean_consultation_fee(self):
        fee = self.cleaned_data["consultation_fee"]
        if fee <= 0:
            raise forms.ValidationError("Fee must be greater than zero.")
        return fee


class EnquiryForm(BootstrapMixin, forms.Form):
    name = forms.CharField(max_length=100)
    email = forms.EmailField()
    doctor = forms.ModelChoiceField(queryset=Doctor.objects.all(), required=False,
                                    empty_label="-- Any doctor --")
    message = forms.CharField(widget=forms.Textarea(attrs={"rows": 4}), min_length=10)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()
