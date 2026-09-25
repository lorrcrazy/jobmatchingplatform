from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
# Create your views here.
from recruiters.models import Message
from accounts.models import Recruiter
from django.contrib.auth.models import User

def index(request):
    return render(request, 'home/index.html')

@login_required
def chat(request, text):
    chat_messages = []
    if (text != request.user):
         u = User.objects.filter(username=text).first()
         chat_messages = list(Message.objects.filter(sender=request.user, recipient=u)) + list(Message.objects.filter(sender=u, recipient=request.user))
         chat_messages.sort(key=lambda m: m.date)
    template_data = {}
    template_data['text'] = text
    template_data['chat_messages'] = chat_messages
    template_data['recruiter'] = Recruiter.objects.filter(user=request.user).first() != None
    userset = set()
    for m in Message.objects.filter(sender=request.user):
        userset.add(m.recipient)
    for m in Message.objects.filter(recipient=request.user):
            userset.add(m.sender)
    template_data['users'] = userset
    return render(request, 'home/chat.html', {'template_data': template_data})

@login_required
def send(request,recipient):
    if request.method == 'POST' and request.POST['comment'] != '':
        u = User.objects.filter(username=recipient).first()
        if u is None:
            return redirect('home.chat', text=request.user.username)
        m = Message()
        m.sender = request.user
        m.recipient = u
        m.message = request.POST['comment']
        m.save()
        return redirect('home.chat', text=recipient)
    else:
        return redirect('home.chat', text=recipient)