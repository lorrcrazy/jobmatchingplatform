from django.shortcuts import render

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
def message(request):
    template_data = {}
    template_data['title'] = 'Message'
    return render(request, 'recruiters/message.html', {'template_data' : template_data})
