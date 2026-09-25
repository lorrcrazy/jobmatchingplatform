from django.shortcuts import render
from .forms import CustomUserCreationForm
from django.shortcuts import redirect
from django.contrib.auth import login as auth_login, authenticate
from django.contrib.auth.decorators import login_required
from .models import Recruiter, Jobseeker

def signup(request):
    template_data = {}
    template_data['title'] = 'Sign Up'
    if request.method == 'GET':
        template_data['form'] = CustomUserCreationForm()
        return render(request, 'accounts/signup.html',{'template_data': template_data})
    elif request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('accounts.login')
        else:
            template_data['form'] = form
            return render(request, 'accounts/signup.html', {'template_data': template_data})

def login(request):
    template_data = {}
    template_data['title'] = 'Login'
    if request.method == 'GET':
        return render(request, 'accounts/login.html',{'template_data': template_data})
    elif request.method == 'POST':
        user = authenticate(request, username = request.POST['username'], password = request.POST['password'])
        if user is None:
            template_data['error'] = 'The username or password is incorrect.'
            return render(request, 'accounts/login.html', {'template_data': template_data})
        else:
            auth_login(request, user)
            j =  Jobseeker.objects.filter(user=request.user).first()
            r = Recruiter.objects.filter(user=request.user).first()
            if (j is None and r is None):
                return redirect('accounts.choose_signup')
            if (j is None):
                return redirect('recruiters.index')
            if (r is None):
                 return redirect('jobseekers.index')
            return redirect('home.index')


@login_required
def choose_signup(request):
    template_data = {}
    template_data['title'] = 'Pick Your Side'
    return render(request, 'accounts/choose_signup.html', {'template_data': template_data})


@login_required 
def jobseeker_signup(request):
    if request.method == 'GET':
        jobseeker =  Jobseeker.objects.filter(user=request.user).first()
        if (jobseeker is None):
            template_data = {}
            template_data['title'] = 'Job Seeker | Signup'
            return render(request, 'accounts/jobseeker_signup.html', {'template_data' : template_data})
        return redirect('jobseekers.index')
    if request.method == 'POST':
        jobseeker = Jobseeker()
        jobseeker.user = request.user
        jobseeker.save()
        return redirect('jobseekers.index')


@login_required
def recruiter_signup(request):
    if request.method == 'GET':
        recruiter = Recruiter.objects.filter(user=request.user).first()
        if (recruiter is None):
            template_data = {}
            template_data['title'] = 'Recruiter | Signup'
            return render(request, 'accounts/recruiter_signup.html', {'template_data': template_data})
        return redirect('recruiters.index')
    elif request.method == 'POST':
        recruiter = Recruiter()
        recruiter.user = request.user
        recruiter.save()
        return redirect('recruiters.index')
