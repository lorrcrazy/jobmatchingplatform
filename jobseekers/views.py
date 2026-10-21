import math
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.forms import inlineformset_factory
from .models import Profile, WorkExperience, Education, Skill, Application
from .forms import ProfileForm, ExperienceForm, EducationForm, SkillForm, ApplicationForm
from recruiters.models import Job

from accounts.models import Recruiter
# Create your views here.
def index(request):
    template_data = {}
    template_data['title'] = 'Job Seekers'
    form = None
    applications = []
    archived_applications = []
    if request.user.is_authenticated:
        if request.method == 'POST':
            form = ApplicationForm(request.POST)
            if form.is_valid():
                application = form.save(commit=False)
                application.user = request.user
                application.save()
                return redirect('jobseekers_index')
        else:
            form = ApplicationForm()
        applications = request.user.applications.filter(archived=False)
        archived_applications = request.user.applications.filter(archived=True)
    return render(request, 'jobseekers/index.html', {
        'template_data': template_data,
        'form': form,
        'applications': applications,
        'archived_applications': archived_applications,
        'status_choices': Application.STATUS_CHOICES,
    })

@login_required
def update_application_status(request, application_id):
    application = get_object_or_404(Application, id=application_id, user=request.user)
    if request.method == 'POST':
        status = request.POST.get('status')
        if status in dict(Application.STATUS_CHOICES):
            application.status = status
            application.save()
    return redirect('jobseekers_index')

@login_required
def archive_application(request, application_id):
    application = get_object_or_404(Application, id=application_id, user=request.user)
    if request.method == 'POST':
        application.archived = True
        application.save()
    return redirect('jobseekers_index')

@login_required
def unarchive_application(request, application_id):
    application = get_object_or_404(Application, id=application_id, user=request.user)
    if request.method == 'POST':
        application.archived = False
        application.save()
    return redirect('jobseekers_index')

@login_required
def edit_profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    ExperienceFormSet = inlineformset_factory(Profile, WorkExperience, form=ExperienceForm, extra=1, can_delete=True)
    EducationFormSet = inlineformset_factory(Profile, Education, form=EducationForm, extra=1, can_delete=True)
    SkillFormSet = inlineformset_factory(Profile, Skill, form=SkillForm, extra=2, can_delete=True)
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=profile)
        exp_formset = ExperienceFormSet(request.POST, instance=profile)
        edu_formset = EducationFormSet(request.POST, instance=profile)
        skill_formset = SkillFormSet(request.POST, instance=profile)
        if form.is_valid():
            form.save()
        if exp_formset.is_valid():
            exp_formset.save()
        if edu_formset.is_valid():
            edu_formset.save()
        if skill_formset.is_valid():
            skill_formset.save()
        return redirect('view_profile', username=request.user.username)

    else:
        form = ProfileForm(instance=profile)
        exp_formset = ExperienceFormSet(instance=profile)
        edu_formset = EducationFormSet(instance=profile)
        skill_formset = SkillFormSet(instance=profile)

    return render(request, 'jobseekers/edit_profile.html', {
        'form': form,
        'exp_formset': exp_formset,
        'edu_formset': edu_formset,
        'skill_formset': skill_formset,
        'template_data': {'title': 'Edit Profile'},
    })

def view_profile(request, username):
    profile = get_object_or_404(Profile, user__username = username)
    isRecruiter = Recruiter.objects.filter(user=request.user).first() != None
    return render(request, 'jobseekers/view_profile.html', {'profile': profile, 'isRecruiter' : isRecruiter})
    is_owner = profile.is_owner(request.user)
    return render(request, 'jobseekers/view_profile.html', {
        'profile': profile,
        'is_owner': is_owner,
        'can_view_profile': is_owner or profile.recruiter_can_view_profile(),
        'can_view_headline': is_owner or profile.recruiter_can_view('headline'),
        'can_view_links': is_owner or profile.recruiter_can_view('links'),
        'can_view_experience': is_owner or profile.recruiter_can_view('experience'),
        'can_view_education': is_owner or profile.recruiter_can_view('education'),
        'can_view_skills': is_owner or profile.recruiter_can_view('skills'),
        'template_data': {'title': profile.user.username + "'s Profile"},
    })

@login_required
def add_experience(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ExperienceForm(request.POST)
        if form.is_valid():
            experience = form.save(commit=False)
            experience.profile = profile
            experience.save()
            return redirect('/jobseekers/profile/' + request.user.username + '/')
    else:
        form = ExperienceForm()
    return render(request, 'jobseekers/add_item.html', {'form': form, 'title': 'Add Work Experience'})

@login_required
def add_education(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = EducationForm(request.POST)
        if form.is_valid():
            education = form.save(commit=False)
            education.profile = profile
            education.save()
            return redirect('/jobseekers/profile/' + request.user.username + '/')
    else:
        form = EducationForm()
    return render(request, 'jobseekers/add_item.html', {'form': form, 'title': 'Add Education'})

@login_required
def add_skill(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = SkillForm(request.POST)
        if form.is_valid():
            skill = form.save(commit=False)
            skill.profile = profile
            skill.save()
            return redirect('/jobseekers/profile/' + request.user.username + '/')
    else:
        form = SkillForm()
    return render(request, 'jobseekers/add_item.html', {'form': form, 'title': 'Add Skill'})

@login_required
def profiles(request):
    search_term = request.GET.get('search')
    if search_term:
        p = Profile.objects.filter(name__icontains=search_term)
    else:
        p  = Profile.objects.all()
    return render(request, 'jobseekers/profiles.html', {'profilelist': p, 'title': 'Profiles'})
def calculate_distance(lat1, lon1, lat2, lon2):
    R = 3958.8
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (math.sin(d_lat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

@login_required
def mapfilter_wdummy(request):
    user_lat = 33.7743
    user_lon = -84.3957
    dummy_job_locs = [
        {"title": "Software Engineer (Tech Square)", "lat": 33.7760, "lon": -84.3890},
        {"title": "Machine Learning Engineer (Midtown)", "lat": 33.7840, "lon": -84.3850},
        {"title": "Web Developer (Buckhead)", "lat": 33.8480, "lon": -84.3680},
        {"title": "Data Scientist (Downtown)", "lat": 33.7550, "lon": -84.3900},
    ]

    max_dist = float(request.GET.get('distance', 0.5))
    filtered_jobs = []
    for job in dummy_job_locs:
        distance = calculate_distance(user_lat, user_lon, job["lat"], job["lon"])
        if distance <= max_dist:
            job['distance'] = round(distance, 2)
            filtered_jobs.append(job)

    return render(request, 'jobseekers/map_filter.html', {'jobs': filtered_jobs, 'max_dist': max_dist, 'user_loc': "Price Gilbert Library"})
