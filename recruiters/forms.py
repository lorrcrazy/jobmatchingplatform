from django import forms

from .models import Job


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            'title',
            'description',
            'required_skills',
            'location',
            'salary_min',
            'salary_max',
            'work_mode',
            'visa_sponsorship',
            'location',
            'latitude',
            'longitude',
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'required_skills': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 3,
                    'placeholder': 'For example: Python, Django, SQL',
                }
            ),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'salary_min': forms.NumberInput(
                attrs={'class': 'form-control', 'min': 0, 'step': '0.01'}
            ),
            'salary_max': forms.NumberInput(
                attrs={'class': 'form-control', 'min': 0, 'step': '0.01'}
            ),
            'work_mode': forms.Select(attrs={'class': 'form-select'}),
            'visa_sponsorship': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'latitude': forms.HiddenInput(),
            'longitude': forms.HiddenInput(),
        }

    def clean(self):
        cleaned_data = super().clean()
        salary_min = cleaned_data.get('salary_min')
        salary_max = cleaned_data.get('salary_max')
        if (
            salary_min is not None
            and salary_max is not None
            and salary_max < salary_min
        ):
            self.add_error(
                'salary_max',
                'Maximum salary must be greater than or equal to minimum salary.',
            )
        return cleaned_data
