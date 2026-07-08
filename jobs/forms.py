import re

from django import forms
from django.core.validators import FileExtensionValidator

from .models import Candidate, JobApplication

MAX_RESUME_SIZE_MB = 5


class CandidateForm(forms.ModelForm):
    resume = forms.FileField(
        required=False,
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx'])],
        widget=forms.ClearableFileInput(attrs={
            'class': 'form-control', 'accept': '.pdf,.doc,.docx',
        }),
        help_text="PDF or Word, up to 5MB.",
    )

    class Meta:
        model = Candidate
        fields = ['full_name', 'email', 'phone', 'portfolio_url', 'skills', 'resume']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Jordan Smith', 'required': True,
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control', 'placeholder': 'jordan@example.com', 'required': True,
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': '+91 98765 43210', 'required': True,
            }),
            'portfolio_url': forms.URLInput(attrs={
                'class': 'form-control', 'placeholder': 'https://your-portfolio.dev',
            }),
            'skills': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Python, Django, React', 'maxlength': 200,
            }),
        }

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        digits = re.sub(r'[^\d]', '', phone)
        if len(digits) < 7 or len(digits) > 15:
            raise forms.ValidationError("Enter a valid phone number (7-15 digits).")
        return phone

    def clean_skills(self):
        skills = self.cleaned_data.get('skills', '')
        if len(skills) > 200:
            raise forms.ValidationError("Skills list is too long (200 characters max).")
        return skills

    def clean_resume(self):
        resume = self.cleaned_data.get('resume')
        if resume and resume.size > MAX_RESUME_SIZE_MB * 1024 * 1024:
            raise forms.ValidationError(f"Resume must be under {MAX_RESUME_SIZE_MB}MB.")
        return resume


class JobApplicationForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = ['cover_letter']
        widgets = {
            'cover_letter': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 4,
                'placeholder': "Tell the recruiter why you're a great fit (optional)",
            }),
        }
