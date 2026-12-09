"""
Seed the portfolio database with the initial records.

Safe to run repeatedly (it runs on every Render deploy): it only CREATES
records that are missing and never overwrites anything edited in admin.
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from portfolio.models import Experience, Project, Skill

# Only the assignment titles, categories and the tool named in each title are
# seeded. Everything else is left blank and shows as "pending" until written.
PROJECTS = [
    {"slug": "chatbot-project", "title": "Chatbot Project",
     "category": Project.Category.CONVERSATIONAL_AI, "tools_used": ""},
    {"slug": "n8n-agent-workflow-project", "title": "n8n Agent Workflow Project",
     "category": Project.Category.AUTOMATION, "tools_used": "n8n"},
    {"slug": "langchain-agent-project", "title": "LangChain Agent Project",
     "category": Project.Category.AUTOMATION, "tools_used": "LangChain"},
    {"slug": "google-ai-studio-media-project", "title": "Google AI Studio Media Project",
     "category": Project.Category.GENERATIVE_MEDIA, "tools_used": "Google AI Studio"},
    {"slug": "machine-learning-project-scikit-learn", "title": "Machine Learning Project (scikit-learn)",
     "category": Project.Category.MACHINE_LEARNING, "tools_used": "Python\nscikit-learn"},
    {"slug": "campus-skillswap-django-project", "title": "Campus SkillSwap Django Project",
     "category": Project.Category.WEB_DEVELOPMENT, "tools_used": "Python\nDjango"},
]

G = Skill.Group
SKILLS = [
    (G.FINANCE, ["Financial forecasting", "Budgeting", "Variance analysis", "Financial modeling",
                 "Excel", "EPM / Hyperion"], ""),
    (G.TECHNICAL, ["Python", "SQL", "Databricks", "PowerPoint"], ""),
    (G.AI, ["Chatbot development", "n8n", "LangChain", "Google AI Studio", "scikit-learn", "Django"],
     "Course / project exposure"),
    (G.GLOBAL, ["Cultural intelligence research", "International operations",
                "Cross-cultural collaboration"], ""),
    (G.CERTIFICATION, ["Microsoft Office Specialist: Excel Associate", "Global Business Certificate"], ""),
    (G.LANGUAGE, ["English", "Spanish"], None),
]
LANGUAGE_NOTES = {"English": "", "Spanish": "Elementary"}

K = Experience.Kind
EXPERIENCE = [
    dict(kind=K.WORK, organization="Sally Beauty Holdings", role="IT Finance & Capital Intern",
         dates="June – August 2026", sort_order=1,
         highlights="Analyzed AI and data platform costs\n"
                    "Built enterprise AI cost forecasts\n"
                    "Prepared executive presentations"),
    dict(kind=K.WORK, organization="Sally Beauty Holdings", role="IT Finance & Capital Intern",
         dates="June – August 2025", sort_order=2,
         highlights="Built Excel forecasting models covering $2M+ in technology spend\n"
                    "Developed dashboards for technology spend\n"
                    "Performed budget-to-actual variance analysis"),
    dict(kind=K.WORK, organization="Morning Marvels", role="Financial Operations Intern",
         location="London, United Kingdom", dates="January – April 2025", is_international=True,
         sort_order=3,
         highlights="Prepared monthly P&L reporting supporting over £20,000 in operational expenses\n"
                    "Tracked inventory and sales\n"
                    "Supported go-to-market work associated with a 25% increase in early traffic "
                    "in the first month"),
    dict(kind=K.RESEARCH, organization="Baylor University", role="Global Business Research Student",
         dates="September 2025 – Present", sort_order=1,
         highlights="Conducted literature reviews on cultural intelligence\n"
                    "Administered cultural and emotional intelligence surveys\n"
                    "Worked with COIL (Collaborative Online International Learning) partner data"),
    dict(kind=K.LEADERSHIP, organization="Alpha Phi", role="Vice President of Diversity, Equity & Inclusion",
         sort_order=1),
    dict(kind=K.LEADERSHIP, organization="McBride Worldwide", role="Student Ambassador", sort_order=2),
]


class Command(BaseCommand):
    help = "Create initial projects, skills and experience entries (never overwrites existing records)."

    @transaction.atomic
    def handle(self, *args, **options):
        created = {"projects": 0, "skills": 0, "experience": 0}

        for order, data in enumerate(PROJECTS, start=1):
            slug = data["slug"]
            defaults = {k: v for k, v in data.items() if k != "slug"}
            defaults["sort_order"] = order
            _, was_created = Project.objects.get_or_create(slug=slug, defaults=defaults)
            created["projects"] += was_created

        for group, names, note in SKILLS:
            for order, name in enumerate(names, start=1):
                skill_note = LANGUAGE_NOTES.get(name, "") if note is None else note
                _, was_created = Skill.objects.get_or_create(
                    name=name, group=group, defaults={"note": skill_note, "sort_order": order}
                )
                created["skills"] += was_created

        for data in EXPERIENCE:
            lookup = {k: data.get(k, "") for k in ("organization", "role", "dates")}
            defaults = {k: v for k, v in data.items() if k not in lookup}
            _, was_created = Experience.objects.get_or_create(**lookup, defaults=defaults)
            created["experience"] += was_created

        self.stdout.write(self.style.SUCCESS(
            "Seed complete — created {projects} projects, {skills} skills, "
            "{experience} experience entries (existing records untouched).".format(**created)
        ))
