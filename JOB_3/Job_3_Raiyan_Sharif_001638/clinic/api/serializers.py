from datetime import date

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from rest_framework import serializers

from clinic.dao import AppointmentRequestDAO
from clinic.fields import PhoneNumberField
from clinic.models import AppointmentRequest, Department, Doctor, PatientProfile

User = get_user_model()


def _normalize_phone(value):
    """Validate and normalize a Bangladeshi mobile number using PhoneNumberField."""
    field = PhoneNumberField()
    try:
        return field.clean(value)
    except DjangoValidationError as exc:
        raise serializers.ValidationError(exc.messages) from exc


class DepartmentSerializer(serializers.ModelSerializer):
    doctor_count = serializers.IntegerField(source="doctors.count", read_only=True)

    class Meta:
        model = Department
        fields = ["id", "name", "floor", "doctor_count"]


class DoctorSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)

    class Meta:
        model = Doctor
        fields = [
            "id",
            "name",
            "department",
            "department_name",
            "specialization",
            "joining_date",
            "consultation_fee",
            "is_available",
        ]

    def validate_consultation_fee(self, value):
        if value <= 0:
            raise serializers.ValidationError("Fee must be greater than zero.")
        return value


class PatientRegistrationSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True, default="")
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=20)
    address = serializers.CharField()
    password1 = serializers.CharField(write_only=True, style={"input_type": "password"})
    password2 = serializers.CharField(write_only=True, style={"input_type": "password"})

    def validate_username(self, value):
        username = value.strip()
        if User.objects.filter(username__iexact=username).exists():
            raise serializers.ValidationError("This username is already taken.")
        return username

    def validate_email(self, value):
        email = value.strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return email

    def validate_phone(self, value):
        return _normalize_phone(value)

    def validate(self, attrs):
        p1, p2 = attrs.get("password1"), attrs.get("password2")
        if p1 != p2:
            raise serializers.ValidationError({"password2": ["The two passwords do not match."]})
        try:
            validate_password(p1)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password1": list(exc.messages)}) from exc
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password1"],
            first_name=validated_data["first_name"],
            last_name=validated_data.get("last_name", ""),
            is_active=False,
        )
        PatientProfile.objects.create(
            user=user,
            phone=validated_data["phone"],
            address=validated_data["address"],
        )
        return user


class PatientProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    first_name = serializers.CharField(source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)

    class Meta:
        model = PatientProfile
        fields = ["username", "email", "first_name", "last_name", "phone", "address"]

    def validate_phone(self, value):
        return _normalize_phone(value)


class AppointmentRequestSerializer(serializers.ModelSerializer):
    patient = serializers.IntegerField(source="patient.id", read_only=True)
    patient_username = serializers.CharField(source="patient.username", read_only=True)
    doctor_name = serializers.CharField(source="doctor.name", read_only=True)

    class Meta:
        model = AppointmentRequest
        fields = [
            "id",
            "patient",
            "patient_username",
            "doctor",
            "doctor_name",
            "appointment_date",
            "problem",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "patient", "patient_username", "doctor_name", "status", "created_at"]

    def validate_doctor(self, doctor):
        if not doctor.is_available:
            raise serializers.ValidationError("This doctor is currently not available.")
        return doctor

    def validate_appointment_date(self, value):
        if value < date.today():
            raise serializers.ValidationError("The appointment date cannot be in the past.")
        return value

    def validate(self, attrs):
        request = self.context.get("request")
        patient = request.user if request else None
        doctor = attrs.get("doctor")
        appointment_date = attrs.get("appointment_date")
        if patient and doctor and appointment_date:
            if AppointmentRequest.objects.filter(
                patient=patient, doctor=doctor, appointment_date=appointment_date
            ).exists():
                raise serializers.ValidationError(
                    "You already requested an appointment with this doctor on this date."
                )
        return attrs

    def create(self, validated_data):
        patient = self.context["request"].user
        return AppointmentRequestDAO.create(
            patient=patient,
            doctor=validated_data["doctor"],
            appointment_date=validated_data["appointment_date"],
            problem=validated_data["problem"],
        )
