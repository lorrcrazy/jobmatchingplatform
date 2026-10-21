import json
from django.shortcuts import get_object_or_404, render, redirect
from django.http import HttpResponseForbidden
import json
from .forms import JobForm
from .models import Job, Message, User
from accounts.models import Recruiter
from django.utils import timezone
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.mail import send_mail
from django.http import HttpResponse
from django.contrib import messages
from django.views.decorators.http import require_POST
from jobseekers.models import Application, Profile
from django.urls import reverse

def index(request):
    template_data = {}
    template_data['title'] = 'Recruiters'
    return render(request, 'recruiters/index.html', {'template_data' : template_data})


def _recruiter_for(user):
    return Recruiter.objects.filter(user=user).first()


# User Story 11 - Recruiters can view the job postings they own.
@login_required
def jobs(request):
    recruiter = _recruiter_for(request.user)
    if recruiter is None:
        messages.error(request, 'Only recruiters can manage job postings.')
        return redirect('home.index')

    template_data = {
        'title': 'My Job Postings',
        'jobs': Job.objects.filter(recruiter=recruiter),
    }
    return render(request, 'recruiters/jobs.html', {'template_data': template_data})


# User Story 11 - Recruiters can create job postings.
@login_required
def job_create(request):
    recruiter = _recruiter_for(request.user)
    if recruiter is None:
        messages.error(request, 'Only recruiters can create job postings.')
        return redirect('home.index')

    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.recruiter = recruiter
            job.save()
            messages.success(request, 'Job posting created successfully.')
            return redirect('recruiters.jobs')
    else:
        form = JobForm()

    template_data = {
        'title': 'Post a Job',
        'heading': 'Post a Job',
        'submit_label': 'Create Job Posting',
        'form': form,
    }
    return render(request, 'recruiters/job_form.html', {'template_data': template_data})


# User Story 11 - Recruiters can edit only their own job postings.
@login_required
def job_edit(request, job_id):
    recruiter = _recruiter_for(request.user)
    if recruiter is None:
        messages.error(request, 'Only recruiters can edit job postings.')
        return redirect('home.index')

    job = get_object_or_404(Job, id=job_id, recruiter=recruiter)
    if request.method == 'POST':
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            updated_job = form.save(commit=False)
            updated_job.status = Job.Status.PENDING
            updated_job.save()
            messages.success(request, 'Job posting updated successfully.')
            return redirect('recruiters.jobs')
    else:
        form = JobForm(instance=job)

    template_data = {
        'title': 'Edit Job Posting',
        'heading': 'Edit Job Posting',
        'submit_label': 'Save Changes',
        'form': form,
        'job': job,
    }
    return render(request, 'recruiters/job_form.html', {'template_data': template_data})


def _staff_forbidden(request):
    if not request.user.is_staff:
        return HttpResponseForbidden('Only administrators can moderate job postings.')
    return None


# User Story 22 - Administrators can review all job postings.
@login_required
def job_moderation(request):
    forbidden_response = _staff_forbidden(request)
    if forbidden_response:
        return forbidden_response

    template_data = {
        'title': 'Job Posting Moderation',
        'jobs': Job.objects.select_related('recruiter__user').all(),
    }
    return render(
        request,
        'recruiters/job_moderation.html',
        {'template_data': template_data},
    )


# User Story 22 - Administrators can approve a pending or removed posting.
@login_required
@require_POST
def job_approve(request, job_id):
    forbidden_response = _staff_forbidden(request)
    if forbidden_response:
        return forbidden_response

    job = get_object_or_404(Job, id=job_id)
    job.status = Job.Status.APPROVED
    job.save(update_fields=['status', 'updated_at'])
    messages.success(request, f'"{job.title}" was approved.')
    return redirect('recruiters.job_moderation')


# User Story 22 - Administrators can remove an inappropriate posting.
@login_required
@require_POST
def job_remove(request, job_id):
    forbidden_response = _staff_forbidden(request)
    if forbidden_response:
        return forbidden_response

    job = get_object_or_404(Job, id=job_id)
    job.status = Job.Status.REMOVED
    job.save(update_fields=['status', 'updated_at'])
    messages.success(request, f'"{job.title}" was removed.')
    return redirect('recruiters.job_moderation')

#User Story 14 - Allows recruiter to dm user
def chat(request):
    template_data = {}
    template_data['title'] = 'Chat'
    return render(request, 'recruiters/chat.html', {'template_data' : template_data})

#User Story 14 - Allows recruiter to message a group of users
@login_required
def message(request):
    if request.method == 'GET':
        if Recruiter.objects.filter(user=request.user).first() is not None:
            template_data = {}
            template_data['error'] = ''
            template_data['title'] = 'Message'
            return render(request, 'recruiters/message.html', {'template_data' : template_data})
        return redirect('home.index')
    if request.method == 'POST' and request.POST['comment'] != '' and request.POST['names'] != '':
        users = json.loads(request.POST.get("names"))
        comment = request.POST.get("comment")
        sender = request.user
        for user in  users:
            r = User.objects.filter(username=user).first()
            if r is not None:
                message = Message()
                message.sender = sender
                message.recipient = r
                message.message = comment
                message.save()
        return redirect('recruiters.index')
    else:
        template_data = {}
        template_data['title'] = 'Message'
        template_data['error'] = 'Could not send message.'
        return render(request, 'recruiters/message.html', {'template_data' : template_data})


@login_required
def email(request):
    if request.method == 'POST':
        template_data = {}
        email = request.POST.get('email')
        template_data['title'] = 'Email'
        template_data['email'] = email
        return render(request, 'recruiters/email.html', {'template_data' : template_data})

@login_required
def send_email(request):
    if request.method == 'POST':
        subject = 'You have a new message'
        message = request.POST.get('comment') + '\n\n This message was sent by user: ' + request.user.username
        from_email = None 
        recipient_list = [request.POST.get('email')]
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=from_email,
            recipient_list=recipient_list,
            fail_silently=False, 
        )
        print("Success")
        return redirect('recruiters.index')
    except Exception as e:
        print(e)
        return redirect('recruiters.index')

@login_required
def map(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    applications = Application.objects.filter(job=job).select_related('user__profile')
    applicant_list = []
    for app in applications:
        profile = getattr(app.user, 'profile', None)
        if profile and profile.latitude is not None and profile.longitude is not None:
            profile_url = reverse('view_profile', args=[app.user.username])
            applicant_list.append({
                'name': app.user.get_full_name() or app.user.username,
                'location': profile.location or "Location not specified",
                'lat': profile.latitude,
                'lon': profile.longitude,
                'url': profile_url,
            })

    recruiter_profile = getattr(request.user, 'profile', None)
    default_lat = recruiter_profile.latitude if (recruiter_profile and recruiter_profile.latitude) else 33.7743
    default_lon = recruiter_profile.longitude if (recruiter_profile and recruiter_profile.longitude) else -84.3957

    template_data = {
        'title': f'Applicant Map - {job.title}',
        'job_id': job_id,
        'applicant_data_json': json.dumps(applicant_list),
        'default_lat': default_lat,
        'default_lon': default_lon,
    }
    return render(request, 'recruiters/map.html', {'template_data': template_data})
@login_required
def manage(request, job_id, type):
    if request.method == 'GET':
        search_term = request.GET.get("search")
        STATUS_KEYS = ['applied', 'review', 'interview', 'offer', 'closed']

        
        try:
            target_status = STATUS_KEYS[type]
        except IndexError:
            target_status = 'applied'

        queryset = User.objects.filter(applications__status=target_status)

        if search_term:
            from django.db.models import Q
            queryset = queryset.filter(
                Q(username__icontains=search_term) | 
                Q(email__icontains=search_term) | 
                Q(first_name__icontains=search_term)
            )

        users = queryset.order_by('-applications__created_at').distinct()
        
        template_data = {}
        template_data['title'] = 'Manage Applicants'
        template_data['job'] = get_object_or_404(Job, id=job_id)
        template_data['type'] = type
        template_data['users'] = users
        return render(request, 'recruiters/manage.html', {'template_data' : template_data})
    if request.method == 'POST':
        action = request.POST.get('action')
        user_id = request.POST.get('user_id')
        application = get_object_or_404(Application, user_id=user_id, job_id=job_id)
        if (action == 'reject'):
            application.status = 'closed'
        if (action == 'promote'):
            application.status = request.POST.get('selected_status')
        application.save()
        return redirect('recruiters.index')

@login_required
def view(request, job_id, user_id):
    candidate = get_object_or_404(User, id=user_id)
    application = get_object_or_404(Application, user=candidate, job_id=job_id)
    
    profile = getattr(candidate, 'profile', None)
    
    template_data = {}
    template_data['candidate'] = candidate
    template_data['application'] = application
    template_data['profile'] = profile
    template_data['title'] = candidate.username
    
    return render(request, 'recruiters/view.html', {'template_data': template_data})