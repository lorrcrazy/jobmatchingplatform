from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from accounts.models import Recruiter
from jobseekers.models import Profile
# Create your models here.


class Job(models.Model):
    class WorkMode(models.TextChoices):
        ONSITE = 'ONSITE', 'On-site'
        HYBRID = 'HYBRID', 'Hybrid'
        REMOTE = 'REMOTE', 'Remote'

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending review'
        APPROVED = 'APPROVED', 'Approved'
        REMOVED = 'REMOVED', 'Removed'

    recruiter = models.ForeignKey(
        Recruiter,
        on_delete=models.CASCADE,
        related_name='jobs',
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    required_skills = models.TextField(blank=True)
    location = models.CharField(max_length=255)
    salary_min = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )
    salary_max = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )
    work_mode = models.CharField(
        max_length=10,
        choices=WorkMode.choices,
        default=WorkMode.ONSITE,
    )
    visa_sponsorship = models.BooleanField(default=False)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    location = models.CharField(max_length=255, blank=True, null=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ['-updated_at']

    def clean(self):
        super().clean()
        if (
            self.salary_min is not None
            and self.salary_max is not None
            and self.salary_max < self.salary_min
        ):
            raise ValidationError(
                {'salary_max': 'Maximum salary must be greater than or equal to minimum salary.'}
            )

    def __str__(self):
        return self.title


class Message(models.Model):
    id = models.AutoField(primary_key=True)
    sender = models.ForeignKey(User, related_name='sent_messages', on_delete=models.CASCADE)
    recipient = models.ForeignKey(User, related_name='received_messages', on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)
    message = models.CharField(max_length=1000, blank=True)

    def __str__(self):
            return f"Message: {self.id}"

class Report(models.Model):
    id = models.AutoField(primary_key=True)
    date = models.DateTimeField(auto_now_add=True)
    job_post = models.ForeignKey(Job,
        on_delete=models.CASCADE,null=True,blank=True)
    comment = models.CharField(max_length=255)
    reporter = models.ForeignKey(User, related_name='reporter_user',
        on_delete=models.CASCADE)
    accused_user = models.ForeignKey(User, related_name='user_accused',
            on_delete=models.CASCADE)
    def __str__(self):
        return str(self.id) + ' - ' + self.accused_user.get_full_name()


class SavedSearch(models.Model):
    recruiter = models.ForeignKey(
        Recruiter, on_delete=models.CASCADE, related_name="saved_searches"
    )
    name = models.CharField(max_length=150)
    skill = models.CharField(max_length=255, blank=True)
    location = models.CharField(max_length=255, blank=True)
    project = models.CharField(max_length=255, blank=True)
    seen_profiles = models.ManyToManyField(Profile, blank=True)
    last_viewed_at = models.DateTimeField(auto_now_add=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f" Saved: {self.name}"

