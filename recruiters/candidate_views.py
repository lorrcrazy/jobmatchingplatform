from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from accounts.models import Recruiter
from .candidates import recommendations_for_jobs
from .candidates import search_candidates as find_candidates
from .models import Job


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
