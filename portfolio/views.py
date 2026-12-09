import json

from django.conf import settings
from django.core.cache import cache
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from . import chatbot
from .models import Experience, Project, Skill
from .profile import EDUCATION, FOCUS_AREAS


def _skills_by_group():
    groups = []
    for value, label in Skill.Group.choices:
        items = Skill.objects.filter(group=value)
        if items:
            groups.append({"key": value, "label": label, "skills": items})
    return groups


def home(request):
    featured = [p for p in Project.objects.filter(featured=True) if not p.is_pending][:3]
    context = {
        "focus_areas": FOCUS_AREAS,
        "featured_projects": featured,
        "all_projects": Project.objects.all() if not featured else None,
    }
    return render(request, "portfolio/home.html", context)


def about(request):
    context = {
        "education": EDUCATION,
        "work": Experience.objects.filter(kind=Experience.Kind.WORK),
        "research": Experience.objects.filter(kind=Experience.Kind.RESEARCH),
        "leadership": Experience.objects.filter(kind=Experience.Kind.LEADERSHIP),
        "international": Experience.objects.filter(is_international=True),
    }
    return render(request, "portfolio/about.html", context)


def project_list(request):
    projects = Project.objects.all()
    active = request.GET.get("category", "")
    valid = dict(Project.Category.choices)
    if active in valid:
        projects = projects.filter(category=active)
    else:
        active = ""
    used = set(Project.objects.values_list("category", flat=True))
    categories = [(value, label) for value, label in Project.Category.choices if value in used]
    context = {"projects": projects, "categories": categories, "active_category": active}
    return render(request, "portfolio/project_list.html", context)


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug)
    siblings = list(Project.objects.values_list("slug", "title"))
    index = next(i for i, (s, _) in enumerate(siblings) if s == project.slug)
    context = {
        "project": project,
        "prev_project": siblings[index - 1] if index > 0 else None,
        "next_project": siblings[index + 1] if index < len(siblings) - 1 else None,
    }
    return render(request, "portfolio/project_detail.html", context)


def skills(request):
    return render(request, "portfolio/skills.html", {"skill_groups": _skills_by_group()})


def resume(request):
    context = {
        "education": EDUCATION,
        "work": Experience.objects.filter(kind=Experience.Kind.WORK),
        "research": Experience.objects.filter(kind=Experience.Kind.RESEARCH),
        "leadership": Experience.objects.filter(kind=Experience.Kind.LEADERSHIP),
        "skill_groups": _skills_by_group(),
    }
    return render(request, "portfolio/resume.html", context)


def contact(request):
    return render(request, "portfolio/contact.html")


def _client_ip(request):
    # Render (and most hosts) put the real visitor IP first in X-Forwarded-For.
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    return forwarded.split(",")[0].strip() or request.META.get("REMOTE_ADDR", "unknown")


def _over_limit(key, limit, seconds):
    """Count one use of `key`; True once more than `limit` uses happen within `seconds`."""
    cache.add(key, 0, seconds)
    try:
        count = cache.incr(key)
    except ValueError:  # key expired between add() and incr()
        cache.set(key, 1, seconds)
        count = 1
    return count > limit


@require_POST
def chat(request):
    """JSON endpoint for the chat bubble: {"message": str, "history": [...]} -> {"reply": str}."""
    try:
        data = json.loads(request.body or b"{}")
    except ValueError:
        return JsonResponse({"error": "Invalid request."}, status=400)

    message = data.get("message") if isinstance(data, dict) else None
    if not isinstance(message, str) or not message.strip():
        return JsonResponse({"error": "Please type a question."}, status=400)
    message = message.strip()
    if len(message) > chatbot.MAX_MESSAGE_CHARS:
        return JsonResponse(
            {"error": f"Please keep questions under {chatbot.MAX_MESSAGE_CHARS} characters."}, status=400
        )

    ip = _client_ip(request)
    if _over_limit(f"chat:ip:{ip}", settings.CHAT_PER_VISITOR_LIMIT, 600):
        return JsonResponse({"error": "You've asked a lot of questions. Please wait a few minutes."}, status=429)
    if _over_limit("chat:daily", settings.CHAT_DAILY_LIMIT, 60 * 60 * 24):
        return JsonResponse(
            {"error": "The assistant has reached today's limit. Please use the Contact page instead."}, status=429
        )

    try:
        reply = chatbot.ask_gemini(message, data.get("history"))
    except chatbot.ChatbotError as exc:
        return JsonResponse({"error": str(exc)}, status=503)
    return JsonResponse({"reply": reply})


def page_not_found(request, exception):
    return render(request, "404.html", status=404)
