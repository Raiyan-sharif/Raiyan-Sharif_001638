"""Emails: account activation link and appointment status notifications."""
from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode


def send_activation_email(request, user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    link = request.build_absolute_uri(reverse("clinic:activate", args=[uid, token]))
    body = render_to_string("emails/activation.txt", {"user": user, "link": link})
    send_mail("Activate your Green Life Clinic account", body,
              settings.DEFAULT_FROM_EMAIL, [user.email])


def send_appointment_status_email(appointment):
    patient = appointment.patient
    if not patient.email:
        return 0
    body = render_to_string("emails/appointment_status.txt", {"a": appointment, "user": patient})
    return send_mail(f"Your appointment request was {appointment.status.lower()}", body,
                     settings.DEFAULT_FROM_EMAIL, [patient.email])
