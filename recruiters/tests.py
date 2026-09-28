from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.models import Recruiter

from .models import Job


class JobPostingManagementTests(TestCase):
    """User Story 11: recruiters can manage their own job postings."""

    def setUp(self):
        self.recruiter_user = User.objects.create_user(
            username="recruiter", password="pass"
        )
        self.recruiter = Recruiter.objects.create(user=self.recruiter_user)
        self.other_user = User.objects.create_user(
            username="other_recruiter", password="pass"
        )
        self.other_recruiter = Recruiter.objects.create(user=self.other_user)

    def job_data(self, title="Software Engineer"):
        return {
            "title": title,
            "description": "Build and test software.",
            "required_skills": "Python, Django",
            "location": "Atlanta",
            "salary_min": "90000",
            "salary_max": "120000",
            "work_mode": Job.WorkMode.HYBRID,
            "visa_sponsorship": "on",
        }

    def test_recruiter_dashboard_shows_job_management_link(self):
        self.client.force_login(self.recruiter_user)
        response = self.client.get(reverse("recruiters.index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Manage Job Postings")

    def test_recruiter_can_create_pending_job(self):
        self.client.force_login(self.recruiter_user)
        response = self.client.post(
            reverse("recruiters.job_create"), self.job_data()
        )
        self.assertRedirects(response, reverse("recruiters.jobs"))
        job = Job.objects.get(title="Software Engineer")
        self.assertEqual(job.recruiter, self.recruiter)
        self.assertEqual(job.status, Job.Status.PENDING)

    def test_recruiter_can_edit_own_job_and_resubmit_it(self):
        job = Job.objects.create(
            recruiter=self.recruiter,
            title="Old Title",
            description="Old description",
            location="Atlanta",
            status=Job.Status.APPROVED,
        )
        self.client.force_login(self.recruiter_user)
        response = self.client.post(
            reverse("recruiters.job_edit", kwargs={"job_id": job.id}),
            self.job_data(title="Updated Title"),
        )
        self.assertRedirects(response, reverse("recruiters.jobs"))
        job.refresh_from_db()
        self.assertEqual(job.title, "Updated Title")
        self.assertEqual(job.status, Job.Status.PENDING)

    def test_recruiter_cannot_edit_another_recruiters_job(self):
        job = Job.objects.create(
            recruiter=self.other_recruiter,
            title="Private Job",
            description="Owned by someone else",
            location="Atlanta",
        )
        self.client.force_login(self.recruiter_user)
        response = self.client.get(
            reverse("recruiters.job_edit", kwargs={"job_id": job.id})
        )
        self.assertEqual(response.status_code, 404)


class JobModerationTests(TestCase):
    """User Story 22: staff administrators moderate job postings."""

    def setUp(self):
        recruiter_user = User.objects.create_user("recruiter", password="pass")
        recruiter = Recruiter.objects.create(user=recruiter_user)
        self.job = Job.objects.create(
            recruiter=recruiter,
            title="Job to Review",
            description="Description",
            location="Atlanta",
        )
        self.staff_user = User.objects.create_user(
            "admin", password="pass", is_staff=True
        )
        self.regular_user = User.objects.create_user("regular", password="pass")

    def test_staff_can_open_moderation_page(self):
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("recruiters.job_moderation"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.job.title)

    def test_staff_can_approve_and_remove_job(self):
        self.client.force_login(self.staff_user)
        approve = self.client.post(
            reverse("recruiters.job_approve", kwargs={"job_id": self.job.id})
        )
        self.job.refresh_from_db()
        approved_status = self.job.status
        remove = self.client.post(
            reverse("recruiters.job_remove", kwargs={"job_id": self.job.id})
        )
        self.job.refresh_from_db()
        self.assertRedirects(approve, reverse("recruiters.job_moderation"))
        self.assertEqual(approved_status, Job.Status.APPROVED)
        self.assertRedirects(remove, reverse("recruiters.job_moderation"))
        self.assertEqual(self.job.status, Job.Status.REMOVED)

    def test_non_staff_cannot_open_moderation_page(self):
        self.client.force_login(self.regular_user)
        response = self.client.get(reverse("recruiters.job_moderation"))
        self.assertEqual(response.status_code, 403)
