from django.shortcuts import get_object_or_404, render, redirect
import json
from .forms import JobForm
from .models import Job, Message, User
from accounts.models import Recruiter
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.http import HttpResponse
from django.contrib import messages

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





