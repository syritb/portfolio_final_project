from django.urls import path

from . import views

app_name = "portfolio"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("projects/", views.project_list, name="project_list"),
    path("projects/<slug:slug>/", views.project_detail, name="project_detail"),
    path("skills/", views.skills, name="skills"),
    path("resume/", views.resume, name="resume"),
    path("contact/", views.contact, name="contact"),
    path("chat/", views.chat, name="chat"),
]
