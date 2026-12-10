from io import StringIO
from unittest.mock import patch
from urllib.error import URLError

from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from .github import repo_info
from .models import ContactMessage, Project

# Tests run with DEBUG off; skip the compiled static manifest that collectstatic builds.
PLAIN_STATIC = override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
)


@PLAIN_STATIC
class PagesTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", stdout=StringIO())

    def setUp(self):
        cache.clear()

    @patch("portfolio.views.repo_info", return_value=None)
    def test_every_page_loads(self, _):
        names = ["home", "about", "project_list", "skills", "resume", "contact"]
        for name in names:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)
        for project in Project.objects.all():
            self.assertEqual(self.client.get(project.get_absolute_url()).status_code, 200, project.slug)

    def test_unknown_project_is_404(self):
        self.assertEqual(self.client.get("/projects/nope/").status_code, 404)

    def test_category_filter(self):
        response = self.client.get(reverse("project_list") + "?category=mis4322")
        self.assertEqual([p.slug for p in response.context["projects"]], ["mark-it-down"])


@PLAIN_STATIC
class ContactTest(TestCase):
    def test_message_is_saved(self):
        data = {"name": "Jeff", "email": "jeff@example.com", "message": "Nice work."}
        response = self.client.post(reverse("contact"), data, follow=True)
        self.assertContains(response, "I will get back to you soon")
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_bot_trap_blocks_spam(self):
        data = {"name": "Bot", "email": "bot@example.com", "message": "spam", "website": "x"}
        self.client.post(reverse("contact"), data)
        self.assertEqual(ContactMessage.objects.count(), 0)


class GitHubTest(TestCase):
    def setUp(self):
        cache.clear()

    @patch("portfolio.github._get", side_effect=URLError("down"))
    def test_github_outage_returns_none(self, _):
        self.assertIsNone(repo_info("eli-herman/ai-portfolio"))

    def test_blank_repo_skips_the_api(self):
        self.assertIsNone(repo_info(""))
