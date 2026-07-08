from django.contrib import admin

from .models import Candidate, Company, JobApplication, JobPosting


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'website')
    search_fields = ('name', 'location')


@admin.register(JobPosting)
class JobPostingAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'job_type', 'location', 'is_active', 'posted_date')
    list_filter = ('job_type', 'is_active', 'company')
    search_fields = ('title', 'required_skills')


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'phone', 'resume')
    search_fields = ('full_name', 'email')


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ('candidate', 'job', 'status', 'applied_at')
    list_filter = ('status', 'job')
    search_fields = ('candidate__full_name', 'job__title')
