from django.db import models
from django.utils import timezone


class Company(models.Model):
    name = models.CharField(max_length=100)
    website = models.URLField(blank=True)
    location = models.CharField(max_length=100)
    logo_url = models.URLField(blank=True, default="https://via.placeholder.com/100")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Companies"


class JobPosting(models.Model):
    JOB_TYPES = [
        ('FULL', 'Full-Time'),
        ('PART', 'Part-Time'),
        ('REMOTE', 'Remote Work'),
        ('INTERN', 'Internship'),
    ]
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='jobs')
    title = models.CharField(max_length=150)
    job_type = models.CharField(max_length=10, choices=JOB_TYPES, default='FULL')
    location = models.CharField(max_length=100, default="Remote")
    required_skills = models.CharField(
        max_length=200, help_text="Comma separated e.g. Python, Django, SQL"
    )
    salary_range = models.CharField(max_length=50, default="Competitive")
    description = models.TextField()
    is_active = models.BooleanField(default=True)
    posted_date = models.DateField(auto_now_add=True)
    application_deadline = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['-posted_date']

    def __str__(self):
        return f"{self.title} at {self.company.name}"

    @property
    def skills_list(self):
        return [s.strip() for s in self.required_skills.split(',') if s.strip()]

    @property
    def is_remote(self):
        return self.job_type == 'REMOTE' or 'remote' in self.location.lower()

    @property
    def deadline_soon(self):
        if not self.application_deadline:
            return False
        return 0 <= (self.application_deadline - timezone.now().date()).days <= 5

    @property
    def applicant_count(self):
        return self.applications.count()


class Candidate(models.Model):
    full_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    portfolio_url = models.URLField(blank=True)
    skills = models.CharField(max_length=200, blank=True)
    resume = models.FileField(upload_to='resumes/%Y/%m/', blank=True, null=True)

    def __str__(self):
        return f"{self.full_name} ({self.email})"


class JobApplication(models.Model):
    STATUS_STAGES = [
        ('APPLIED', 'Application Received'),
        ('REVIEW', 'Under HR Review'),
        ('SHORTLIST', 'Shortlisted for Interview'),
        ('REJECTED', 'Not Selected'),
    ]
    job = models.ForeignKey(JobPosting, on_delete=models.CASCADE, related_name='applications')
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name='applications')
    cover_letter = models.TextField(blank=True)
    status = models.CharField(max_length=15, choices=STATUS_STAGES, default='APPLIED')
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['job', 'candidate']
        ordering = ['-applied_at']

    def __str__(self):
        return f"{self.candidate.full_name} -> {self.job.title} ({self.get_status_display()})"

    @property
    def status_index(self):
        """0-based position of this application's status in the pipeline, for the progress track UI."""
        order = ['APPLIED', 'REVIEW', 'SHORTLIST', 'REJECTED']
        return order.index(self.status)
