from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Experience, Project, Skill

EXPECTED_TITLES = [
    "Chatbot Project",
    "n8n Agent Workflow Project",
    "LangChain Agent Project",
    "Google AI Studio Media Project",
    "Machine Learning Project (scikit-learn)",
    "Campus SkillSwap Django Project",
]


class SeedCommandTests(TestCase):
    def test_seed_creates_six_projects_with_exact_titles(self):
        call_command("seed_portfolio", verbosity=0)
        self.assertEqual(list(Project.objects.values_list("title", flat=True)), EXPECTED_TITLES)
        self.assertTrue(Skill.objects.exists())
        self.assertTrue(Experience.objects.exists())

    def test_seed_is_repeatable_and_does_not_overwrite_edits(self):
        call_command("seed_portfolio", verbosity=0)
        project = Project.objects.get(slug="chatbot-project")
        project.summary = "Edited in admin."
        project.save()
        call_command("seed_portfolio", verbosity=0)
        self.assertEqual(Project.objects.count(), 6)
        self.assertEqual(Project.objects.get(slug="chatbot-project").summary, "Edited in admin.")

    def test_seeded_projects_are_pending_not_fabricated(self):
        call_command("seed_portfolio", verbosity=0)
        for project in Project.objects.all():
            self.assertTrue(project.is_pending)
            self.assertEqual(project.github_url, "")


class PublicPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_portfolio", verbosity=0)

    def test_all_static_pages_render(self):
        for name in ["home", "about", "project_list", "skills", "resume", "contact"]:
            with self.subTest(page=name):
                response = self.client.get(reverse(f"portfolio:{name}"))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "Syrit Bansi")

    def test_every_project_detail_renders_all_ten_sections(self):
        sections = ["Business Problem", "Tools Used", "Key Features", "My Role / Contribution",
                    "Biggest Challenge", "What I Learned", "Links", "Back to projects"]
        for project in Project.objects.all():
            with self.subTest(project=project.slug):
                response = self.client.get(project.get_absolute_url())
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, project.title)
                for heading in sections:
                    self.assertContains(response, heading)
                self.assertContains(response, "Screenshot")  # placeholder visual

    def test_completed_fields_replace_pending_state(self):
        project = Project.objects.get(slug="langchain-agent-project")
        project.summary = "An agent that answers finance questions."
        project.business_problem = "Analysts spend hours on lookups."
        project.contribution = "Built the agent."
        project.github_url = "https://github.com/syritb/example"
        project.save()
        response = self.client.get(project.get_absolute_url())
        self.assertContains(response, "An agent that answers finance questions.")
        self.assertContains(response, "View on GitHub")
        self.assertNotContains(response, "Write-up pending")

    def test_unknown_slug_returns_404(self):
        response = self.client.get("/projects/does-not-exist/")
        self.assertEqual(response.status_code, 404)

    def test_category_filter(self):
        response = self.client.get(reverse("portfolio:project_list"), {"category": "automation"})
        self.assertContains(response, "n8n Agent Workflow Project")
        self.assertContains(response, "LangChain Agent Project")
        self.assertNotContains(response, "Campus SkillSwap Django Project")

    def test_invalid_category_shows_all(self):
        response = self.client.get(reverse("portfolio:project_list"), {"category": "bogus"})
        self.assertEqual(len(response.context["projects"]), 6)

    def test_contact_links_are_exact(self):
        response = self.client.get(reverse("portfolio:contact"))
        self.assertContains(response, "mailto:syritb@gmail.com")
        self.assertContains(response, "https://www.linkedin.com/in/syrit-bansi")
        self.assertContains(response, "https://github.com/syritb")

    def test_featured_completed_projects_appear_on_home(self):
        project = Project.objects.get(slug="chatbot-project")
        project.summary, project.business_problem, project.contribution = "S", "P", "C"
        project.featured = True
        project.save()
        response = self.client.get(reverse("portfolio:home"))
        self.assertContains(response, "Featured projects")

    def test_resume_shows_pdf_when_configured(self):
        response = self.client.get(reverse("portfolio:resume"))
        self.assertContains(response, "Download PDF")
        self.assertContains(response, "Syrit_Bansi_Resume.pdf")

    def test_resume_falls_back_to_html_without_pdf(self):
        from unittest import mock
        from . import profile
        with mock.patch.dict(profile.PROFILE, {"resume_pdf": ""}):
            response = self.client.get(reverse("portfolio:resume"))
        self.assertNotContains(response, "Download PDF")
        self.assertContains(response, "Sally Beauty Holdings")


class AdminAccessTests(TestCase):
    def test_anonymous_cannot_access_admin_edit(self):
        call_command("seed_portfolio", verbosity=0)
        project = Project.objects.first()
        response = self.client.get(reverse("admin:portfolio_project_change", args=[project.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response["Location"])

    def test_staff_can_edit_projects(self):
        call_command("seed_portfolio", verbosity=0)
        user = get_user_model().objects.create_superuser("admin", "a@example.com", "pass12345!")
        self.client.force_login(user)
        project = Project.objects.first()
        response = self.client.get(reverse("admin:portfolio_project_change", args=[project.pk]))
        self.assertEqual(response.status_code, 200)


class ModelTests(TestCase):
    def test_slug_autogenerates_and_lists_split(self):
        project = Project.objects.create(
            title="My New Project", category=Project.Category.MACHINE_LEARNING,
            tools_used="Python, pandas", key_features="One\nTwo",
        )
        self.assertEqual(project.slug, "my-new-project")
        self.assertEqual(project.tools_list, ["Python", "pandas"])
        self.assertEqual(project.features_list, ["One", "Two"])
