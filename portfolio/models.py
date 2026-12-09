from django.core.exceptions import ValidationError
from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


def _split_lines(value):
    """Split a newline- or comma-separated text field into a clean list."""
    if not value:
        return []
    sep = "\n" if "\n" in value else ","
    return [item.strip(" •-\t\r") for item in value.split(sep) if item.strip(" •-\t\r")]


def validate_image_size(file):
    limit = getattr(settings, "MAX_IMAGE_UPLOAD_BYTES", 5 * 1024 * 1024)
    if file.size > limit:
        raise ValidationError(f"Image must be smaller than {limit // (1024 * 1024)} MB.")


class Project(models.Model):
    class Category(models.TextChoices):
        CONVERSATIONAL_AI = "conversational-ai", "Conversational AI"
        AUTOMATION = "automation", "Automation & Agents"
        GENERATIVE_MEDIA = "generative-media", "Generative Media"
        MACHINE_LEARNING = "machine-learning", "Machine Learning"
        WEB_DEVELOPMENT = "web-development", "Web Development"

    title = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    summary = models.CharField("one-sentence summary", max_length=255, blank=True)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=40, choices=Category.choices)
    tools_used = models.TextField(blank=True, help_text="One tool per line (or comma-separated).")
    business_problem = models.TextField(blank=True)
    key_features = models.TextField(blank=True, help_text="One feature per line.")
    contribution = models.TextField("your role / contribution", blank=True)
    challenges = models.TextField("biggest challenge", blank=True)
    lessons_learned = models.TextField("what you learned", blank=True)
    image = models.ImageField(
        upload_to="projects/",
        blank=True,
        validators=[
            FileExtensionValidator(["png", "jpg", "jpeg", "webp", "gif"]),
            validate_image_size,
        ],
        help_text="Optional upload. On Render, prefer 'static image' unless a persistent disk is attached.",
    )
    static_image = models.CharField(
        max_length=200,
        blank=True,
        help_text="Path inside the static folder, e.g. img/projects/chatbot.png (version-controlled, deploy-safe).",
    )
    image_alt = models.CharField("image alt text", max_length=200, blank=True)
    github_url = models.URLField("GitHub URL", blank=True)
    demo_url = models.URLField("demo URL", blank=True)
    featured = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "title"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:140]
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("portfolio:project_detail", args=[self.slug])

    @property
    def tools_list(self):
        return _split_lines(self.tools_used)

    @property
    def features_list(self):
        return _split_lines(self.key_features)

    CATEGORY_ICONS = {
        "conversational-ai": "bi-chat-dots",
        "automation": "bi-diagram-3",
        "generative-media": "bi-image",
        "machine-learning": "bi-bar-chart-line",
        "web-development": "bi-window-stack",
    }

    @property
    def category_icon(self):
        return self.CATEGORY_ICONS.get(self.category, "bi-folder2-open")

    @property
    def has_visual(self):
        return bool(self.static_image or self.image)

    @property
    def alt_text(self):
        return self.image_alt or f"Screenshot of {self.title}"

    @property
    def is_pending(self):
        """True while the core write-up fields have not been filled in."""
        return not all([self.summary, self.business_problem, self.contribution])


class Skill(models.Model):
    class Group(models.TextChoices):
        FINANCE = "finance", "Finance"
        TECHNICAL = "technical", "Technical Tools"
        AI = "ai", "AI Coursework"
        GLOBAL = "global", "Global Business"
        CERTIFICATION = "certification", "Certifications"
        LANGUAGE = "language", "Languages"

    name = models.CharField(max_length=120)
    group = models.CharField(max_length=20, choices=Group.choices)
    note = models.CharField(max_length=160, blank=True, help_text="Optional context, e.g. 'Course project exposure'.")
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["group", "sort_order", "name"]
        constraints = [models.UniqueConstraint(fields=["name", "group"], name="unique_skill_per_group")]

    def __str__(self):
        return f"{self.name} ({self.get_group_display()})"


class Experience(models.Model):
    class Kind(models.TextChoices):
        WORK = "work", "Professional Experience"
        RESEARCH = "research", "Research"
        LEADERSHIP = "leadership", "Leadership"

    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.WORK)
    organization = models.CharField(max_length=150)
    role = models.CharField(max_length=150)
    location = models.CharField(max_length=120, blank=True)
    dates = models.CharField(max_length=80, blank=True, help_text="Display text, e.g. 'June – August 2026'.")
    highlights = models.TextField(blank=True, help_text="One bullet per line.")
    is_international = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["kind", "sort_order"]
        constraints = [
            models.UniqueConstraint(fields=["organization", "role", "dates"], name="unique_experience_entry")
        ]

    def __str__(self):
        return f"{self.role} — {self.organization}"

    @property
    def highlights_list(self):
        return [h.strip(" •-") for h in self.highlights.splitlines() if h.strip(" •-")]
