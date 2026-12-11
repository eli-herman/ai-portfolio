from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ContactForm
from .github import repo_info
from .models import Project, Skill

# Projects with an interactive visual in templates/portfolio/widgets/<slug>.html
WIDGETS = {"eligrad", "game-ratings-ml"}


def home(request):
    return render(
        request,
        "portfolio/home.html",
        {
            "hermos": Project.objects.filter(slug="hermos").first(),
            "projects": Project.objects.exclude(slug="hermos"),
        },
    )


def about(request):
    return render(request, "portfolio/about.html")


def project_list(request):
    category = request.GET.get("category", "")
    projects = Project.objects.all()
    if category:
        projects = projects.filter(category=category)
    return render(
        request,
        "portfolio/project_list.html",
        {
            "projects": projects,
            "categories": Project.CATEGORY_CHOICES,
            "active": category,
        },
    )


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug)
    if slug == "hermos":
        return render(request, "portfolio/hermos.html", {"project": project})
    siblings = list(Project.objects.values_list("slug", "title"))
    index = [s for s, _ in siblings].index(slug)
    return render(
        request,
        "portfolio/project_detail.html",
        {
            "project": project,
            "repo": repo_info(project.github_repo),
            "widget": f"portfolio/widgets/{slug}.html" if slug in WIDGETS else None,
            "previous": siblings[index - 1] if index > 0 else None,
            "next": siblings[index + 1] if index + 1 < len(siblings) else None,
        },
    )


def skills(request):
    grouped = [
        (label, Skill.objects.filter(category=key))
        for key, label in Skill.CATEGORY_CHOICES
    ]
    return render(request, "portfolio/skills.html", {"grouped": grouped})


def resume(request):
    return render(request, "portfolio/resume.html")


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Got it. I will get back to you soon.")
            return redirect("contact")
    else:
        form = ContactForm()
    return render(request, "portfolio/contact.html", {"form": form})
