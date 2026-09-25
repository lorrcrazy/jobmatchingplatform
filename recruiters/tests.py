from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from accounts.models import Recruiter
from .models import Job


class JobPostingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='recruiter', password='test-pass-123')
        self.recruiter = Recruiter.objects.create(user=self.user)
        self.other_user = User.objects.create_user(username='other', password='test-pass-123')
        self.other_recruiter = Recruiter.objects.create(user=self.other_user)

    def test_recruiter_can_create_job(self):
        self.client.login(username='recruiter', password='test-pass-123')
        response = self.client.post(
            reverse('recruiters.job_create'),
            {
                'title': 'Software Engineer',
                'description': 'Build and maintain Django applications.',
                'required_skills': 'Python, Django',
                'location': 'Atlanta, GA',
                'salary_min': '90000',
                'salary_max': '120000',
                'work_mode': Job.WorkMode.HYBRID,
                'visa_sponsorship': 'on',
            },
        )

        self.assertRedirects(response, reverse('recruiters.jobs'))
        job = Job.objects.get(title='Software Engineer')
        self.assertEqual(job.recruiter, self.recruiter)
        self.assertEqual(job.status, Job.Status.PENDING)

    def test_non_recruiter_cannot_create_job(self):
        non_recruiter = User.objects.create_user(username='candidate', password='test-pass-123')
        self.client.login(username='candidate', password='test-pass-123')

        response = self.client.get(reverse('recruiters.job_create'))

        self.assertRedirects(response, reverse('home.index'))

    def test_recruiter_can_edit_own_job(self):
        job = Job.objects.create(
            recruiter=self.recruiter,
            title='Junior Developer',
            description='Original description',
            location='Atlanta, GA',
            status=Job.Status.APPROVED,
        )
        self.client.login(username='recruiter', password='test-pass-123')

        response = self.client.post(
            reverse('recruiters.job_edit', args=[job.id]),
            {
                'title': 'Senior Developer',
                'description': 'Updated description',
                'required_skills': 'Python',
                'location': 'Remote',
                'salary_min': '',
                'salary_max': '',
                'work_mode': Job.WorkMode.REMOTE,
            },
        )

        self.assertRedirects(response, reverse('recruiters.jobs'))
        job.refresh_from_db()
        self.assertEqual(job.title, 'Senior Developer')
        self.assertEqual(job.work_mode, Job.WorkMode.REMOTE)
        self.assertEqual(job.status, Job.Status.PENDING)

    def test_recruiter_cannot_edit_another_recruiters_job(self):
        job = Job.objects.create(
            recruiter=self.other_recruiter,
            title='Private Job',
            description='Owned by another recruiter',
            location='New York, NY',
        )
        self.client.login(username='recruiter', password='test-pass-123')

        response = self.client.get(reverse('recruiters.job_edit', args=[job.id]))

        self.assertEqual(response.status_code, 404)

    def test_salary_maximum_cannot_be_below_minimum(self):
        self.client.login(username='recruiter', password='test-pass-123')

        response = self.client.post(
            reverse('recruiters.job_create'),
            {
                'title': 'Software Engineer',
                'description': 'Build applications.',
                'required_skills': 'Python',
                'location': 'Atlanta, GA',
                'salary_min': '120000',
                'salary_max': '90000',
                'work_mode': Job.WorkMode.ONSITE,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Maximum salary must be greater than or equal to minimum salary.')
        self.assertFalse(Job.objects.exists())


class JobModerationTests(TestCase):
    def setUp(self):
        self.recruiter_user = User.objects.create_user(
            username='recruiter',
            password='test-pass-123',
        )
        self.recruiter = Recruiter.objects.create(user=self.recruiter_user)
        self.admin = User.objects.create_user(
            username='administrator',
            password='test-pass-123',
            is_staff=True,
        )
        self.job = Job.objects.create(
            recruiter=self.recruiter,
            title='Backend Engineer',
            description='Develop APIs and services.',
            location='Atlanta, GA',
        )

    def test_anonymous_user_must_log_in_to_view_moderation_page(self):
        response = self.client.get(reverse('recruiters.job_moderation'))

        expected_url = f"{reverse('accounts.login')}?next={reverse('recruiters.job_moderation')}"
        self.assertRedirects(response, expected_url)

    def test_non_admin_cannot_view_moderation_page(self):
        self.client.login(username='recruiter', password='test-pass-123')

        response = self.client.get(reverse('recruiters.job_moderation'))

        self.assertEqual(response.status_code, 403)

    def test_admin_can_view_all_jobs(self):
        self.client.login(username='administrator', password='test-pass-123')

        response = self.client.get(reverse('recruiters.job_moderation'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.job.title)
        self.assertContains(response, self.recruiter_user.username)

    def test_admin_can_approve_job(self):
        self.client.login(username='administrator', password='test-pass-123')

        response = self.client.post(
            reverse('recruiters.job_approve', args=[self.job.id])
        )

        self.assertRedirects(response, reverse('recruiters.job_moderation'))
        self.job.refresh_from_db()
        self.assertEqual(self.job.status, Job.Status.APPROVED)

    def test_admin_can_remove_job(self):
        self.client.login(username='administrator', password='test-pass-123')

        response = self.client.post(
            reverse('recruiters.job_remove', args=[self.job.id])
        )

        self.assertRedirects(response, reverse('recruiters.job_moderation'))
        self.job.refresh_from_db()
        self.assertEqual(self.job.status, Job.Status.REMOVED)

    def test_non_admin_cannot_change_job_status(self):
        self.client.login(username='recruiter', password='test-pass-123')

        response = self.client.post(
            reverse('recruiters.job_approve', args=[self.job.id])
        )

        self.assertEqual(response.status_code, 403)
        self.job.refresh_from_db()
        self.assertEqual(self.job.status, Job.Status.PENDING)

    def test_status_actions_reject_get_requests(self):
        self.client.login(username='administrator', password='test-pass-123')

        approve_response = self.client.get(
            reverse('recruiters.job_approve', args=[self.job.id])
        )
        remove_response = self.client.get(
            reverse('recruiters.job_remove', args=[self.job.id])
        )

        self.assertEqual(approve_response.status_code, 405)
        self.assertEqual(remove_response.status_code, 405)
