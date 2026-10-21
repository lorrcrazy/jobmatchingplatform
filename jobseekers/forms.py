import requests
from django import forms
from .models import Profile, WorkExperience, Education, Skill, Application

class ProfileForm(forms.ModelForm):
    hide_profile_from_recruiters = forms.BooleanField(required=False, label="Hide my entire profile from recruiters")
    hide_headline_from_recruiters = forms.BooleanField(required=False, label="Hide headline from recruiters")
    hide_links_from_recruiters = forms.BooleanField(required=False, label="Hide portfolio and GitHub from recruiters")
    hide_experience_from_recruiters = forms.BooleanField(required=False, label="Hide work history from recruiters")
    hide_education_from_recruiters = forms.BooleanField(required=False, label="Hide education from recruiters")
    hide_skills_from_recruiters = forms.BooleanField(required=False, label="Hide skills from recruiters")
    hide_location_from_recruiters = forms.BooleanField(required=False, label="Hide location from recruiters")
    hide_preferred_commute_radius_from_recruiters = forms.BooleanField(required=False, label="Hide preferred commute radius from recruiters")

    location = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Woodstock, GA'})
    )
    preferred_commute_radius = forms.FloatField(
        label="Preferred Commute Radius (miles)",
        required=False,
        initial=25.0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5', 'min': '1'})
    )
    class Meta:
        model = Profile
        fields = ['headline', 'website_link', 'github_link', 'email', 'location']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        profile = self.instance
        if profile and profile.pk:
            self.fields['hide_profile_from_recruiters'].initial = not profile.is_visible_to_recruiters
            self.fields['hide_headline_from_recruiters'].initial = not profile.show_headline_to_recruiters
            self.fields['hide_links_from_recruiters'].initial = not profile.show_links_to_recruiters
            self.fields['hide_experience_from_recruiters'].initial = not profile.show_experience_to_recruiters
            self.fields['hide_education_from_recruiters'].initial = not profile.show_education_to_recruiters
            self.fields['hide_skills_from_recruiters'].initial = not profile.show_skills_to_recruiters

    def save(self, commit=True):
        profile = super().save(commit=False)
        location_str = self.cleaned_data.get('location')
        if location_str:
            try:
                url = f"https://nominatim.openstreetmap.org/search?q={location_str}&format=json"
                headers = {'User-Agent': 'JobMatchingPlatform/1.0'}
                response = requests.get(url, headers=headers, timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    if data:
                        profile.latitude = float(data[0]['lat'])
                        profile.longitude = float(data[0]['lon'])
            except Exception as e:
                print(f"Geocoding error: {e}")
        profile.is_visible_to_recruiters = not self.cleaned_data.get('hide_profile_from_recruiters')
        profile.show_headline_to_recruiters = not self.cleaned_data.get('hide_headline_from_recruiters')
        profile.show_links_to_recruiters = not self.cleaned_data.get('hide_links_from_recruiters')
        profile.show_experience_to_recruiters = not self.cleaned_data.get('hide_experience_from_recruiters')
        profile.show_education_to_recruiters = not self.cleaned_data.get('hide_education_from_recruiters')
        profile.show_skills_to_recruiters = not self.cleaned_data.get('hide_skills_from_recruiters')
        profile.show_location_to_recruiters = not self.cleaned_data.get('hide_location_from_recruiters')
        profile.show_preferred_commute_radius_to_recruiters = not self.cleaned_data.get('hide_preferred_commute_radius_from_recruiters')
        radius = self.cleaned_data.get('preferred_commute_radius')
        if radius is not None:
            profile.preferred_commute_radius = radius
        elif not profile.preferred_commute_radius:
            profile.preferred_commute_radius = 25.0
        if commit:
            profile.save()
        return profile

class ExperienceForm(forms.ModelForm):
    class Meta:
        model = WorkExperience
        fields = ['company', 'title', 'start_date', 'end_date', 'description']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.required = False

    def clean(self):
        cleaned = super().clean()
        filled = any(cleaned.get(name) for name in ['company', 'title', 'start_date', 'end_date', 'description'])
        if filled and not cleaned.get('company'):
            self.add_error('company', 'This field is required.')
        return cleaned

class EducationForm(forms.ModelForm):
    class Meta:
        model = Education
        fields = ['school', 'degree', 'field_of_study', 'start_year', 'end_year']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.required = False

    def clean(self):
        cleaned = super().clean()
        filled = any(cleaned.get(name) not in (None, '') for name in ['school', 'degree', 'field_of_study', 'start_year', 'end_year'])
        if filled and not cleaned.get('school'):
            self.add_error('school', 'This field is required.')
        return cleaned

class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ['name']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['name'].required = False

class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['company', 'job_title']
        widgets = {
            'company': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Company'}),
            'job_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Job title'}),
        }

class JobApplicationForm(forms.Form):
    note = forms.CharField(
        required=False,
        max_length=1000,
        strip=True,
        label='Note',
    )