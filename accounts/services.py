from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction

from .models import Recruiter, Jobseeker


@transaction.atomic
def change_role(admin_user, user, role):
    if not (admin_user.is_active and admin_user.is_superuser):
        raise PermissionDenied

    if role not in ("jobseeker", "recruiter", "both"):
        raise ValidationError("Invalid role.")

    if user.is_superuser:
        raise ValidationError("Superuser roles cannot be changed here.")

    recruiters = Recruiter.objects.filter(user=user)
    jobseekers = Jobseeker.objects.filter(user=user)

    if role == "jobseeker" and recruiters.filter(jobs__isnull=False).exists():
        raise ValidationError(
            "This user owns job postings and must keep the recruiter role."
        )

    if role in ("recruiter", "both"):
        if not recruiters.exists():
            Recruiter.objects.create(user=user)
    else:
        recruiters.delete()

    if role in ("jobseeker", "both"):
        if not jobseekers.exists():
            Jobseeker.objects.create(user=user)
    else:
        jobseekers.delete()