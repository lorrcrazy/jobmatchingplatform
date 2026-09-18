from django.shortcuts import render

# Create your views here.
def index(request):
    template_data = {}
    template_data['title'] = 'Job Seekers'
    return render(request, 'jobseekers/index.html', template_data)