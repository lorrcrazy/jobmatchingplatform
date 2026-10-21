from django.shortcuts import render, redirect
from django.contrib.auth import login as auth_login, authenticate, logout as auth_logout
from django.utils.http import url_has_allowed_host_and_scheme
from .forms import CustomUserCreationForm
from .models import Recruiter, Jobseeker
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.views.decorators.http import require_POST
from django.db import transaction
from django.contrib.auth.models import User

def _safe_next_url(request):
    next_url = request.POST.get('next') or request.GET.get('next')
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return next_url
    return None

@login_required
@require_POST
@transaction.atomic
def jobseeker_signup(request):
    user = User.objects.select_for_update().get(pk=request.user.pk)

    if (
        Recruiter.objects.filter(user=user).exists()
        or Jobseeker.objects.filter(user=user).exists()
    ):
        return HttpResponseForbidden(
            "Please contact an administrator to change your role."
        )

    Jobseeker.objects.create(user=user)
    return redirect("jobseekers_index")


@login_required
@require_POST
@transaction.atomic
def recruiter_signup(request):
    user = User.objects.select_for_update().get(pk=request.user.pk)

    if (
        Recruiter.objects.filter(user=user).exists()
        or Jobseeker.objects.filter(user=user).exists()
    ):
        return HttpResponseForbidden(
            "Please contact an administrator to change your role."
        )

    Recruiter.objects.create(user=user)
    return redirect("recruiters.index")

@login_required
def choose_signup(request):
    template_data = {}
    template_data['title'] = 'Pick Your Side'
    return render(request, 'accounts/choose_signup.html', {'template_data': template_data})

    
def signup(request):
    template_data = {}
    template_data['title'] = 'Sign Up'
    if request.method == 'GET':
        template_data['form'] = CustomUserCreationForm()
        return render(request, 'accounts/signup.html',{'template_data': template_data})
    elif request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            j =  Jobseeker.objects.filter(user=request.user).first()
            r = Recruiter.objects.filter(user=request.user).first()
            if (j is None and r is None):
                return redirect('accounts.choose_signup')
            if (j is None):
                return redirect('recruiters.index')
            if (r is None):
                 return redirect('jobseekers_index')
            return redirect(_safe_next_url(request) or 'home.index')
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
                return redirect('jobseekers_index')
            return redirect(_safe_next_url(request) or 'home.index')


def logout(request):
    auth_logout(request)
    return redirect('home.index')
