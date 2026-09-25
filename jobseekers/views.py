import math
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.forms import inlineformset_factory, widgets
from .models import Profile, WorkExperience, Education, Skill
from .forms import ProfileForm, ExperienceForm, EducationForm, SkillForm

# Create your views here.
def index(request):
    template_data = {}
    template_data['title'] = 'Job Seekers'
    return render(request, 'jobseekers/index.html', template_data)

@login_required
def edit_profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    ExperienceFormSet = inlineformset_factory(Profile, WorkExperience, fields=['company', 'title', 'start_date', 'end_date', 'description'], widgets={'start_date': widgets.DateInput(attrs={'type': 'date'}),'end_date': widgets.DateInput(attrs={'type': 'date'})}, extra=1, can_delete=True)
    EducationFormSet = inlineformset_factory(Profile, Education, fields=['school', 'degree', 'field_of_study', 'start_year', 'end_year'], extra=1, can_delete=True)
    SkillFormSet = inlineformset_factory(Profile, Skill, fields=['name'], extra=2, can_delete=True)
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=profile)
        exp_formset = ExperienceFormSet(request.POST, instance=profile)
        edu_formset = EducationFormSet(request.POST, instance=profile)
        skill_formset = SkillFormSet(request.POST, instance=profile)
        if form.is_valid() and exp_formset.is_valid() and edu_formset.is_valid() and skill_formset.is_valid():
            form.save()
            exp_formset.save()
            edu_formset.save()
            skill_formset.save()
            return redirect('/jobseekers/profile/' + request.user.username + '/')

    else:
        form = ProfileForm(instance=profile)
        exp_formset = ExperienceFormSet(instance=profile)
        edu_formset = EducationFormSet(instance=profile)
        skill_formset = SkillFormSet(instance=profile)

    return render(request, 'jobseekers/edit_profile.html', {'form': form, 'exp_formset': exp_formset, 'edu_formset': edu_formset, 'skill_formset': skill_formset})

def view_profile(request, username):
    profile = get_object_or_404(Profile, user__username = username)
    return render(request, 'jobseekers/view_profile.html', {'profile': profile})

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