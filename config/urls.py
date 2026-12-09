import os

from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("portfolio.urls")),
]

handler404 = "portfolio.views.page_not_found"

# Uploaded screenshots are served in development, or in production only when a
# persistent disk is attached (set SERVE_MEDIA=true and MEDIA_ROOT to the disk
# mount path). Version-controlled static images need none of this.
if settings.DEBUG or os.environ.get("SERVE_MEDIA", "").lower() == "true":
    urlpatterns += [
        re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
    ]
