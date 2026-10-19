import re

from django.db.models import Prefetch

from jobseekers.models import Profile, Skill, WorkExperience


def _terms(text):
    return [part.strip() for part in re.split(r'[,;\n]+', text or '') if part.strip()]


def _contains(value, term):
    return term.lower() in (value or '').lower()


def _skill_matches(name, term):
    if _contains(name, term):
        return True
    return len(name.strip()) >= 3 and _contains(term, name)


def visible_profiles():
    return (
        Profile.objects.filter(is_visible_to_recruiters=True)
        .select_related('user')
        .prefetch_related(
            Prefetch('skills', queryset=Skill.objects.order_by('name')),
            Prefetch('experiences', queryset=WorkExperience.objects.order_by('-start_date')),
        )
    )


def _skills(profile):
    if not profile.show_skills_to_recruiters:
        return []
    return list(profile.skills.all())


def _projects(profile):
    if not profile.show_experience_to_recruiters:
        return []
    return list(profile.experiences.all())


def _project_text(project):
    return ' '.join(part for part in (project.title, project.company, project.description) if part)


def _matches_terms(values, terms):
    matched = []
    for term in terms:
        hit = next((value for value in values if _contains(value, term)), None)
        if hit is None:
            return None
        matched.append(hit)
    return matched


def search_candidates(skill='', location='', project=''):
    skill_terms = _terms(skill)
    project_terms = _terms(project)
    location = (location or '').strip()
    matches = []
    for profile in visible_profiles():
        skills = [item.name for item in _skills(profile)]
        projects = _projects(profile)
        project_labels = [_project_text(item) for item in projects]
        if skill_terms and _matches_terms(skills, skill_terms) is None:
            continue
        if location and not _contains(profile.location, location):
            continue
        matched_projects = []
        if project_terms:
            matched_projects = _matches_terms(project_labels, project_terms)
            if matched_projects is None:
                continue
        matches.append({
            'profile': profile,
            'skills': skills,
            'projects': projects,
            'matched_projects': matched_projects or [],
            'headline': profile.headline if profile.show_headline_to_recruiters else '',
        })
    return matches


def _location_matches(profile, job):
    if not profile.location or not job.location:
        return False
    return _contains(profile.location, job.location) or _contains(job.location, profile.location)


def recommendations_for_jobs(jobs, recruiter_user_id):
    profiles = [
        profile for profile in visible_profiles()
        if profile.user_id != recruiter_user_id
    ]
    grouped = []
    for job in jobs:
        required = _terms(job.required_skills)
        candidates = []
        if required:
            for profile in profiles:
                skills = [item.name for item in _skills(profile)]
                projects = _projects(profile)
                matched_skills = []
                matched_projects = []
                covered = 0
                for term in required:
                    skill_hit = next((name for name in skills if _skill_matches(name, term)), None)
                    project_hit = next((item for item in projects if _contains(_project_text(item), term)), None)
                    if skill_hit is None and project_hit is None:
                        continue
                    covered += 1
                    if skill_hit and skill_hit not in matched_skills:
                        matched_skills.append(skill_hit)
                    if project_hit and project_hit not in matched_projects:
                        matched_projects.append(project_hit)
                if covered == 0:
                    continue
                candidates.append({
                    'profile': profile,
                    'matched_skills': matched_skills,
                    'matched_projects': matched_projects,
                    'location_match': _location_matches(profile, job),
                    'covered': covered,
                    'headline': profile.headline if profile.show_headline_to_recruiters else '',
                })
            candidates.sort(key=lambda item: (-item['covered'], -int(item['location_match']), item['profile'].user.username.lower()))
        grouped.append({
            'job': job,
            'required_skills': required,
            'candidates': candidates[:8],
        })
    return grouped
