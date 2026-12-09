from django.conf import settings

from .profile import PROFILE


def site_profile(request):
    nav = [
        ("portfolio:home", "Home"),
        ("portfolio:about", "About"),
        ("portfolio:project_list", "Projects"),
        ("portfolio:skills", "Skills"),
        ("portfolio:resume", "Resume"),
        ("portfolio:contact", "Contact"),
    ]
    return {
        "profile": PROFILE,
        "nav_items": nav,
        # The chat bubble only appears once a Gemini API key is configured.
        "chat_enabled": bool(getattr(settings, "GEMINI_API_KEY", "")),
    }
