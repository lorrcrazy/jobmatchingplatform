from django import forms
from .models import Profile, WorkExperience, Education, Skill

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['headline', 'website_link', 'github_link', 'email']

class ExperienceForm(forms.ModelForm):
    class Meta:
        model = WorkExperience
        fields = ['company', 'title', 'start_date', 'end_date', 'description']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }

class EducationForm(forms.ModelForm):
    class Meta:
        model = Education
        fields = ['school', 'degree', 'field_of_study', 'start_year', 'end_year']

class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ['name']