from .models import Department


def departments(request):
    """Make the department list available to the navbar on every page."""
    return {"nav_departments": Department.objects.all()}
