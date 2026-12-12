from rest_framework import serializers

from clinic.models import Department, Doctor


class DepartmentSerializer(serializers.ModelSerializer):
    doctor_count = serializers.IntegerField(source="doctors.count", read_only=True)

    class Meta:
        model = Department
        fields = ["id", "name", "floor", "doctor_count"]


class DoctorSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)

    class Meta:
        model = Doctor
        fields = ["id", "name", "department", "department_name", "specialization",
                  "joining_date", "consultation_fee", "is_available"]

    def validate_consultation_fee(self, value):
        if value <= 0:
            raise serializers.ValidationError("Fee must be greater than zero.")
        return value
