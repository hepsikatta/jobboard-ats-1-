import datetime
import random

from django.core.management.base import BaseCommand

from jobs.models import Candidate, Company, JobApplication, JobPosting


COMPANIES = [
    ("Northwind Analytics", "Hyderabad, IN", "https://northwind.example.com"),
    ("Quill & Cursor Labs", "Remote", "https://quillcursor.example.com"),
    ("Vantage Robotics", "Bengaluru, IN", "https://vantagerobotics.example.com"),
    ("Harbor Fintech", "Mumbai, IN", "https://harborfintech.example.com"),
]

JOBS = [
    ("Backend Engineer (Django)", "FULL", "Hyderabad, IN", "Python, Django, PostgreSQL, REST", "₹14L - ₹22L"),
    ("Frontend Developer", "FULL", "Remote", "React, JavaScript, CSS, Bootstrap", "₹10L - ₹16L"),
    ("Data Analyst Intern", "INTERN", "Bengaluru, IN", "SQL, Python, Excel", "₹25,000/mo"),
    ("Full-Stack Developer", "REMOTE", "Remote", "Django, React, SQL, Docker", "₹18L - ₹28L"),
    ("QA Automation Engineer", "PART", "Mumbai, IN", "Python, Selenium, SQL", "₹8L - ₹12L"),
    ("Product Designer", "FULL", "Hyderabad, IN", "Figma, CSS, Prototyping", "₹12L - ₹18L"),
]

CANDIDATES = [
    ("Ananya Rao", "ananya.rao@example.com", "+91 90000 11122", "Python, Django, SQL"),
    ("Kabir Malhotra", "kabir.malhotra@example.com", "+91 90000 33344", "React, JavaScript"),
    ("Sara Fernandes", "sara.fernandes@example.com", "+91 90000 55566", "SQL, Excel, Python"),
]


class Command(BaseCommand):
    help = "Populate the database with demo companies, jobs, candidates and applications."

    def handle(self, *args, **options):
        companies = []
        for name, location, website in COMPANIES:
            company, _ = Company.objects.get_or_create(
                name=name, defaults={"location": location, "website": website}
            )
            companies.append(company)

        jobs = []
        for i, (title, job_type, location, skills, salary) in enumerate(JOBS):
            company = companies[i % len(companies)]
            job, _ = JobPosting.objects.get_or_create(
                title=title,
                company=company,
                defaults={
                    "job_type": job_type,
                    "location": location,
                    "required_skills": skills,
                    "salary_range": salary,
                    "description": (
                        f"{company.name} is hiring a {title}. We're looking for someone "
                        f"comfortable with {skills} who wants to ship real product features "
                        f"from day one."
                    ),
                    "application_deadline": datetime.date.today() + datetime.timedelta(days=random.randint(2, 30)),
                },
            )
            jobs.append(job)

        candidates = []
        for name, email, phone, skills in CANDIDATES:
            candidate, _ = Candidate.objects.get_or_create(
                email=email, defaults={"full_name": name, "phone": phone, "skills": skills}
            )
            candidates.append(candidate)

        statuses = ["APPLIED", "REVIEW", "SHORTLIST", "REJECTED"]
        for i, job in enumerate(jobs):
            candidate = candidates[i % len(candidates)]
            JobApplication.objects.get_or_create(
                job=job, candidate=candidate,
                defaults={"status": statuses[i % len(statuses)], "cover_letter": "Excited to apply!"},
            )

        self.stdout.write(self.style.SUCCESS(
            f"Seeded {len(companies)} companies, {len(jobs)} jobs, {len(candidates)} candidates."
        ))
