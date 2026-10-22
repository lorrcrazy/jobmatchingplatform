from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render, get_object_or_404

from accounts.models import Recruiter
from .candidates import recommendations_for_jobs
from .candidates import search_candidates as find_candidates
from .models import Job
from .models import SavedSearch


def _recruiter_or_home(request):
    recruiter = Recruiter.objects.filter(user=request.user).first()
    if recruiter is None:
        messages.error(request, 'Only recruiters can look for candidates.')
        return None, redirect('home.index')
    return recruiter, None


@login_required
def search_candidates(request):
    recruiter, response = _recruiter_or_home(request)
    if response:
        return response
    skill = request.GET.get('skill', '')
    location = request.GET.get('location', '')
    project = request.GET.get('project', '')
    searched = any(value.strip() for value in (skill, location, project))
    matches = find_candidates(skill, location, project) if searched else []
    return render(request, 'recruiters/candidate_search.html', {
        'template_data': {'title': 'Search Candidates'},
        'recruiter': recruiter,
        'skill': skill,
        'location': location,
        'project': project,
        'searched': searched,
        'matches': matches,
    })


@login_required
def recommend_candidates(request):
    recruiter, response = _recruiter_or_home(request)
    if response:
        return response
    jobs = Job.objects.filter(recruiter=recruiter).exclude(status=Job.Status.REMOVED)
    return render(request, 'recruiters/recommendations.html', {
        'template_data': {'title': 'Candidate Recommendations'},
        'groups': recommendations_for_jobs(jobs, request.user.id),
    })


@login_required
def save_search_view(request):
    recruiter, response = _recruiter_or_home(request)
    if response:
        return response
    if request.method == "POST":
        name = request.POST.get("search_name", "").strip()
        skill = request.POST.get("skill", "").strip()
        location = request.POST.get("location", "").strip()
        project = request.POST.get("project", "").strip()
        if name:
            SavedSearch.objects.create(
                recruiter=recruiter,
                name=name,
                skill=skill,
                location=location,
                project=project,
            )
        searched = any(value.strip() for value in (skill, location, project))
        if searched:
            matches = find_candidates(skill, location, project)
        else:
            matches = [] 
        return render(
            request,
            "recruiters/candidate_search.html",
            {
                "template_data": {"title": "Search Candidates"},
                "recruiter": recruiter,
                "skill": skill,
                "location": location,
                "project": project,
                "searched": searched,
                "matches": matches,
            },
        )


@login_required
def saved_searches_dashboard(request):
    recruiter, response = _recruiter_or_home(request)
    if response:
        return response
    searches = SavedSearch.objects.filter(recruiter=recruiter).order_by('-created_at')
    id = request.GET.get('search', '')
    selected = None
    if id.isdigit():
        selected = searches.filter(pk=id).first()
    if selected is None:
        selected = searches.first()
    matches = []
    if selected:
        matches = find_candidates(selected.skill, selected.location, selected.project)
        seen_ids = set(selected.seen_profiles.values_list('id', flat=True))
        for match in matches:
            match['is_new'] = match['profile'].id not in seen_ids
        selected.seen_profiles.add(*[match['profile'] for match in matches])
    
    return render(request, 'recruiters/saved_searches.html', {
        'template_data': {'title': 'Saved Searches'},
        'recruiter': recruiter,
        'searches': searches,
        'selected': selected,
        'matches': matches,
    })