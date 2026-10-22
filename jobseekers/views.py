import math
import profile
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.forms import inlineformset_factory
from django.views.decorators.http import require_POST
from .models import Profile, WorkExperience, Education, Skill, Application
from .forms import ProfileForm, ExperienceForm, EducationForm, SkillForm, ApplicationForm, JobApplicationForm
from recruiters.models import Job
from django.db.models import Q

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

def open_jobs(request):
    jobs = Job.objects.filter(status=Job.Status.APPROVED).select_related('recruiter__user')
    applications_by_job = {}
    if request.user.is_authenticated:
        applications_by_job = {
            application.job_id: application
            for application in request.user.applications.filter(job__isnull=False)
        }
    for job in jobs:
        job.existing_application = applications_by_job.get(job.id)
    return render(request, 'jobseekers/jobs.html', {
        'template_data': {'title': 'Open Jobs'},
        'jobs': jobs,
    })

@login_required
@require_POST
def apply_to_job(request, job_id):
    job = get_object_or_404(Job, id=job_id, status=Job.Status.APPROVED)
    if job.recruiter.user_id == request.user.id:
        messages.error(request, 'You cannot apply to your own job posting.')
        return redirect('jobseekers_jobs')

    form = JobApplicationForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'Keep the note to 1000 characters or fewer.')
        return redirect('jobseekers_jobs')

    _, created = Application.objects.get_or_create(
        user=request.user,
        job=job,
        defaults={
            'company': job.recruiter.user.username,
            'job_title': job.title,
            'note': form.cleaned_data['note'],
        },
    )
    if created:
        messages.success(request, f'You applied to {job.title}.')
    else:
        messages.info(request, f'You already applied to {job.title}.')
    return redirect('jobseekers_jobs')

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
    profile = get_object_or_404(Profile, user__username=username)
    is_owner = profile.is_owner(request.user)
    is_recruiter = (
        request.user.is_authenticated
        and Recruiter.objects.filter(user=request.user).exists()
    )
    return render(request, 'jobseekers/view_profile.html', {
        'profile': profile,
        'is_owner': is_owner,
        'isRecruiter': is_recruiter,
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
    if lat1 is None or lon1 is None or lat2 is None or lon2 is None:
        return float('inf')
    R = 3958.8
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (math.sin(d_lat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

@login_required
def job_map(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    default_lat = profile.latitude if profile.latitude else 33.7743
    default_lon = profile.longitude if profile.longitude else -84.3957
    default_name = profile.location if (profile and profile.location) else "Atlanta, GA"

    saved_radius = profile.preferred_commute_radius if profile.preferred_commute_radius else 25.0
    raw_lat = request.GET.get('lat')
    raw_lon = request.GET.get('lon')
    raw_dist = request.GET.get('distance')
    user_lat = float(request.GET.get('lat', default_lat))
    user_lon = float(request.GET.get('lon', default_lon))
    max_dist = float(request.GET.get('distance', saved_radius))
    location_name = request.GET.get('place_name') or default_name

    approved_jobs = Job.objects.filter(
        status__iexact='approved',
        latitude__isnull=False,
        longitude__isnull=False
    )
    filtered_jobs = []
    for job in approved_jobs:
        distance = calculate_distance(user_lat, user_lon, job.latitude, job.longitude)
        if distance <= max_dist:
            filtered_jobs.append({
                'title': job.title,
                'company': job.company_name if hasattr(job, 'company_name') else 'Company',
                'location': job.location,
                'lat': job.latitude,
                'lng': job.longitude,
                'distance': round(distance, 2),
                'url': f"/jobseekers/jobs/{job.id}/"
            })

    return render(request, 'jobseekers/map_filter.html', {'jobs': filtered_jobs, 'max_dist': max_dist, 'user_loc': "Price Gilbert Library"})

def recommended_jobs(user, jobs):
    keywords = set()
    profile = Profile.objects.filter(user=user).first()
    if profile:
        for skill in profile.skills.all():
            if skill.name:
                keywords.add(skill.name.lower().strip())
        for edu in profile.education.all():
            if edu.field_of_study:
                keywords.add(edu.field_of_study.lower().strip())
    matched = []
    for job in jobs:
        text = (str(job.required_skills) +  str(job.description) + str(job.title)).lower()
        if any(word in text for word in keywords):
            matched.append(job)
    return matched

def job_board(request):
    jobs = Job.objects.filter(status=Job.Status.APPROVED).select_related("recruiter")
    search = request.GET.get("q", "").strip()
    if search:
        jobs = ( jobs.filter(title__icontains=search)| jobs.filter(required_skills__icontains=search)| jobs.filter(location__icontains=search)| jobs.filter(description__icontains=search) | jobs.filter(recruiter__user__username__icontains=search))
    location = request.GET.get("location", "").strip()
    if location:
        jobs = jobs.filter(location__icontains=location)
    work_modes = request.GET.getlist("work_mode")
    if work_modes:
        jobs = jobs.filter(work_mode__in=work_modes)
    min_salary = request.GET.get("min_salary", "").strip()
    if min_salary:
        jobs = jobs.filter(salary_max__gte=min_salary)
    max_salary = request.GET.get("max_salary", "").strip()
    if max_salary:
        jobs = jobs.filter(salary_min__lte=max_salary)
    visa_sponsorship = request.GET.get("visa_sponsorship") == "true"
    if visa_sponsorship:
        jobs = jobs.filter(visa_sponsorship=True)
    is_recommended = request.GET.get("recommended") == "true"
    if is_recommended and request.user.is_authenticated:
        matched = recommended_jobs(request.user, list(jobs))
        jobs = jobs.filter(id__in=[job.id for job in matched])

    jobs = jobs.order_by("-created_at")
    selected_job = None
    selected_id = request.GET.get("selected_job", "")
    if selected_id.isdigit():
        selected_job = jobs.filter(id=selected_id).first()
    if selected_job is None:
        selected_job = jobs.first()
    user_applied_job_ids = set()
    if request.user.is_authenticated:
        user_applied_job_ids = set(
            Application.objects.filter(user=request.user).values_list("job_id", flat=True)
        )
    params = request.GET.copy()
    params.pop("selected_job", None)
    return render(request, "jobseekers/jobs.html", {
        "template_data": {"title": "Open Jobs"},
        "jobs": jobs,
        "selected_job": selected_job,
        "user_applied_job_ids": user_applied_job_ids,
        "base_query": params.urlencode(),
        "query": search,
        "location": location,
        "work_modes": work_modes,
        "min_salary": min_salary,
        "max_salary": max_salary,
        "visa_sponsorship": visa_sponsorship,
        "is_recommended": is_recommended,
    })
    return render(request, 'jobseekers/job_map.html', {
        'title': 'Job Map',
        'jobs': filtered_jobs,
        'max_dist': max_dist,
        'user_lat': user_lat,
        'user_lon': user_lon,
        'location_name': location_name,
    })

def job_detail(request, job_id):
  job = get_object_or_404(Job, id=job_id)
  template_data = {'title': job.title, 'job': job}
  return render(request, 'jobseekers/job_detail.html', {'template_data': template_data})
