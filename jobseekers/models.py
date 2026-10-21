from django.db import models

# Create your models here.
from django.contrib.auth.models import User

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    headline = models.CharField(max_length=250, blank=True)
    website_link=models.URLField(blank=True, verbose_name="Portfolio Link")
    github_link=models.URLField(blank=True, verbose_name="GitHub Link")
    email=models.EmailField(blank=True, verbose_name="Email")
    location=models.CharField(max_length=255, blank=True, verbose_name="Location")
    preferred_location = models.CharField(max_length=255, blank=True, null=True)
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)
    preferred_commute_radius = models.FloatField(default=25.0)
    is_visible_to_recruiters = models.BooleanField(
        default=True,
        verbose_name="Let recruiters view my profile",
    )
    show_headline_to_recruiters = models.BooleanField(
        default=True,
        verbose_name="Show headline to recruiters",
    )
    show_links_to_recruiters = models.BooleanField(
        default=True,
        verbose_name="Show portfolio and GitHub to recruiters",
    )
    show_experience_to_recruiters = models.BooleanField(
        default=True,
        verbose_name="Show work history to recruiters",
    )
    show_education_to_recruiters = models.BooleanField(
        default=True,
        verbose_name="Show education to recruiters",
    )
    show_skills_to_recruiters = models.BooleanField(
        default=True,
        verbose_name="Show skills to recruiters",
    )
    show_location_to_recruiters = models.BooleanField(
        default=True, 
        verbose_name="Show location to recruiters",
    )
    show_preferred_commute_radius_to_recruiters = models.BooleanField(
        default=True,
        verbose_name="Show preferred commute radius to recruiters",
    )

    def __str__(self):
        return f"{self.user.username}'s Profile"

    def is_owner(self, user):
        return user.is_authenticated and user == self.user

    def recruiter_can_view_profile(self):
        return self.is_visible_to_recruiters

    def recruiter_can_view(self, section):
        if not self.is_visible_to_recruiters:
            return False
        return getattr(self, f'show_{section}_to_recruiters')
    def __str__(self):
        return f"{self.user.username}'s Profile"

class WorkExperience(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='experiences')
    company = models.CharField(max_length=250)
    title = models.CharField(max_length=250, blank=True)
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True, help_text="Leave blank if current")
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.title} at {self.company}"

class Education(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='education')
    school = models.CharField(max_length=250)
    degree = models.CharField(max_length=250, blank=True)
    field_of_study = models.CharField(max_length=250, blank=True)
    start_year = models.IntegerField(blank=True, null=True)
    end_year = models.IntegerField(blank=True, null=True)

    def __str__(self):
        return f"{self.degree} from {self.school}"

class Skill(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='skills')
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Application(models.Model):
    STATUS_APPLIED = 'applied'
    STATUS_REVIEW = 'review'
    STATUS_INTERVIEW = 'interview'
    STATUS_OFFER = 'offer'
    STATUS_CLOSED = 'closed'
    STATUS_CHOICES = [
        (STATUS_APPLIED, 'Applied'),
        (STATUS_REVIEW, 'Review'),
        (STATUS_INTERVIEW, 'Interview'),
        (STATUS_OFFER, 'Offer'),
        (STATUS_CLOSED, 'Closed'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    job = models.ForeignKey(
        'recruiters.Job',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='applications',
    )
    company = models.CharField(max_length=250)
    job_title = models.CharField(max_length=250)
    note = models.CharField(max_length=1000, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_APPLIED)
    archived = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'job'],
                condition=models.Q(job__isnull=False),
                name='unique_application_per_job',
            ),
        ]

    def __str__(self):
        return f"{self.job_title} at {self.company} ({self.get_status_display()})"