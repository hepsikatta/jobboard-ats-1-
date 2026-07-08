from django.contrib import messages
from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.auth.decorators import user_passes_test
from django.db import IntegrityError, transaction
from django.http import JsonResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.views.generic import DetailView, ListView, View

from .forms import CandidateForm, JobApplicationForm
from .models import Company, JobApplication, JobPosting


class JobListView(ListView):
    model = JobPosting
    template_name = 'jobs/job_list.html'
    context_object_name = 'jobs'
    paginate_by = 9

    def get_queryset(self):
        qs = JobPosting.objects.filter(is_active=True).select_related('company')
        q = self.request.GET.get('q', '').strip()
        location = self.request.GET.get('location', '').strip()
        job_type = self.request.GET.get('job_type', '').strip()
        skill = self.request.GET.get('skill', '').strip()

        if q:
            qs = qs.filter(title__icontains=q)
        if location:
            qs = qs.filter(location__icontains=location)
        if job_type:
            qs = qs.filter(job_type=job_type)
        if skill:
            qs = qs.filter(required_skills__icontains=skill)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['job_types'] = JobPosting.JOB_TYPES
        ctx['total_open_roles'] = JobPosting.objects.filter(is_active=True).count()
        ctx['total_companies'] = Company.objects.count()
        # Build a de-duplicated skill tag cloud for the quick-filter chips
        all_skills = set()
        for skills in JobPosting.objects.filter(is_active=True).values_list('required_skills', flat=True):
            for s in skills.split(','):
                s = s.strip()
                if s:
                    all_skills.add(s)
        ctx['skill_cloud'] = sorted(all_skills)[:14]
        ctx['query_params'] = self.request.GET
        return ctx


class JobDetailView(DetailView):
    model = JobPosting
    template_name = 'jobs/job_detail.html'
    context_object_name = 'job'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['form'] = CandidateForm()
        ctx['application_form'] = JobApplicationForm()
        return ctx


class ApplicationCreateView(View):
    """Handles application form submissions and attaches (or reuses) a candidate profile."""

    def post(self, request, pk):
        job = get_object_or_404(JobPosting, pk=pk, is_active=True)
        candidate_form = CandidateForm(request.POST, request.FILES)
        application_form = JobApplicationForm(request.POST)

        if candidate_form.is_valid() and application_form.is_valid():
            email = candidate_form.cleaned_data['email']
            try:
                with transaction.atomic():
                    candidate, _created = candidate_form_save(candidate_form, email)
                    application = application_form.save(commit=False)
                    application.job = job
                    application.candidate = candidate
                    application.save()
                messages.success(
                    request,
                    f"Application submitted for {job.title} at {job.company.name}. "
                    f"You'll hear back as your status moves through the pipeline."
                )
                return redirect('job_detail', pk=job.pk)
            except IntegrityError:
                messages.warning(
                    request,
                    f"You've already applied to {job.title}. We'll keep your existing application on file."
                )
                return redirect('job_detail', pk=job.pk)

        return render(request, 'jobs/job_detail.html', {
            'job': job,
            'form': candidate_form,
            'application_form': application_form,
            'open_modal': True,
        })


def candidate_form_save(candidate_form, email):
    """Reuse an existing candidate profile by email, otherwise create a new one."""
    from .models import Candidate
    existing = Candidate.objects.filter(email=email).first()
    if existing:
        for field in ('full_name', 'phone', 'portfolio_url', 'skills'):
            setattr(existing, field, candidate_form.cleaned_data[field])
        new_resume = candidate_form.cleaned_data.get('resume')
        if new_resume:
            existing.resume = new_resume
        existing.save()
        return existing, False
    candidate = candidate_form.save()
    return candidate, True


def _is_recruiter(user):
    return user.is_authenticated and user.is_staff


class RecruiterDashboardView(UserPassesTestMixin, ListView):
    """Staff-only pipeline dashboard: filter applications by job and update status stages."""
    model = JobApplication
    template_name = 'jobs/recruiter_dashboard.html'
    context_object_name = 'applications'
    raise_exception = False
    login_url = '/admin/login/'

    def test_func(self):
        return _is_recruiter(self.request.user)

    def handle_no_permission(self):
        return redirect(f"{self.login_url}?next={self.request.path}")

    def get_queryset(self):
        qs = JobApplication.objects.select_related('job', 'job__company', 'candidate')
        job_id = self.request.GET.get('job')
        if job_id:
            qs = qs.filter(job_id=job_id)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['jobs'] = JobPosting.objects.all()
        ctx['statuses'] = JobApplication.STATUS_STAGES
        selected_job = self.request.GET.get('job')
        ctx['selected_job'] = int(selected_job) if selected_job else None

        columns = {code: [] for code, _ in JobApplication.STATUS_STAGES}
        for app in ctx['applications']:
            columns[app.status].append(app)

        ctx['pipeline'] = [
            {'code': code, 'label': label, 'applications': columns[code]}
            for code, label in JobApplication.STATUS_STAGES
        ]
        return ctx


@require_POST
@user_passes_test(_is_recruiter, login_url='/admin/login/')
def update_application_status(request, pk):
    application = get_object_or_404(JobApplication, pk=pk)
    new_status = request.POST.get('status')
    valid_statuses = dict(JobApplication.STATUS_STAGES)
    if new_status not in valid_statuses:
        return JsonResponse({'ok': False, 'error': 'Invalid status'}, status=400)

    application.status = new_status
    application.save(update_fields=['status'])

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'ok': True,
            'status': new_status,
            'status_display': valid_statuses[new_status],
        })
    return redirect(request.META.get('HTTP_REFERER', reverse('recruiter_dashboard')))
