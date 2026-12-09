from django.contrib import admin

from .models import Experience, Project, Skill

admin.site.site_header = "Syrit Bansi Portfolio Admin"
admin.site.site_title = "Portfolio Admin"
admin.site.index_title = "Manage portfolio content"


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "featured", "sort_order", "write_up_status", "updated_at")
    list_editable = ("featured", "sort_order")
    list_filter = ("category", "featured")
    search_fields = ("title", "summary", "tools_used")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Basics", {"fields": ("title", "slug", "category", "summary", "featured", "sort_order")}),
        (
            "Project write-up (shown on the detail page)",
            {
                "fields": (
                    "business_problem",
                    "description",
                    "tools_used",
                    "key_features",
                    "contribution",
                    "challenges",
                    "lessons_learned",
                )
            },
        ),
        ("Visual", {"fields": ("static_image", "image", "image_alt")}),
        ("Links", {"fields": ("github_url", "demo_url")}),
        ("Timestamps", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )

    @admin.display(description="Write-up", boolean=False)
    def write_up_status(self, obj):
        return "Pending" if obj.is_pending else "Complete"


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "group", "note", "sort_order")
    list_editable = ("sort_order",)
    list_filter = ("group",)
    search_fields = ("name",)


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ("role", "organization", "kind", "dates", "is_international", "sort_order")
    list_editable = ("sort_order",)
    list_filter = ("kind", "is_international")
    search_fields = ("organization", "role")
