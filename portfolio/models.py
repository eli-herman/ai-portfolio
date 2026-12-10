from django.db import models
from django.urls import reverse


class Project(models.Model):
    """One portfolio project. Each one gets its own detail page."""

    CATEGORY_CHOICES = [
        ("venture", "Venture"),
        ("course", "MIS 4357 · AI"),
        ("mis4322", "MIS 4322"),
    ]

    title = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    order = models.PositiveIntegerField(default=0)
    featured = models.BooleanField(default=False)

    summary = models.CharField("one-sentence summary", max_length=300)
    business_problem = models.TextField()
    tools_used = models.CharField(max_length=400, help_text="Comma-separated.")
    key_features = models.TextField(help_text="One feature per line.")
    role = models.TextField("my role / contribution")
    challenge = models.TextField("biggest challenge")
    lessons_learned = models.TextField("what I learned")

    flow = models.CharField(
        max_length=400,
        blank=True,
        help_text="Steps separated by '>'. Drawn as the project's flow diagram.",
    )
    image = models.CharField(
        max_length=200, blank=True, help_text="Static path, e.g. portfolio/img/x.png"
    )
    image_caption = models.CharField(max_length=200, blank=True)
    github_repo = models.CharField(
        max_length=100, blank=True, help_text="owner/name of a public repo. Shows live repo data."
    )
    github_url = models.URLField(blank=True)
    demo_url = models.URLField(blank=True)
    link_note = models.CharField(
        max_length=200, blank=True, help_text="Shown when there is no public link."
    )

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("project_detail", args=[self.slug])

    @property
    def repo_url(self):
        if self.github_repo:
            return f"https://github.com/{self.github_repo}"
        return self.github_url

    @property
    def tools_list(self):
        return [t.strip() for t in self.tools_used.split(",") if t.strip()]

    @property
    def features_list(self):
        return [f.strip() for f in self.key_features.splitlines() if f.strip()]

    @property
    def flow_steps(self):
        return [s.strip() for s in self.flow.split(">") if s.strip()]


class Skill(models.Model):
    CATEGORY_CHOICES = [
        ("ai", "AI systems"),
        ("eng", "Engineering"),
        ("ops", "Infrastructure & security"),
        ("biz", "Business"),
    ]

    name = models.CharField(max_length=80)
    category = models.CharField(max_length=10, choices=CATEGORY_CHOICES)
    detail = models.CharField(max_length=200, blank=True)
    where_used = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["category", "order"]

    def __str__(self):
        return self.name


class ContactMessage(models.Model):
    """Messages from the contact form. Read them in the Django admin."""

    name = models.CharField(max_length=100)
    email = models.EmailField()
    company = models.CharField(max_length=100, blank=True)
    message = models.TextField(max_length=3000)
    created = models.DateTimeField(auto_now_add=True)
    handled = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return f"{self.name} · {self.created:%Y-%m-%d}"
