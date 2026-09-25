from django.shortcuts import render, redirect
import json
from .models import Message, User
from accounts.models import Recruiter
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.http import HttpResponse

def index(request):
    template_data = {}
    template_data['title'] = 'Recruiters'
    return render(request, 'recruiters/index.html', {'template_data' : template_data})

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





