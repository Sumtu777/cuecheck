from django.urls import path

from . import views

urlpatterns = [
    path("", views.project_list, name="project_list"),
    path("projects/new/", views.project_create, name="project_create"),
    path("projects/<int:pk>/", views.project_detail, name="project_detail"),
    path("projects/<int:pk>/submit/", views.project_submit, name="project_submit"),
    path("projects/<int:pk>/review/", views.project_review, name="project_review"),
    path("reviews/", views.review_list, name="review_list"),
    path("projects/<int:pk>/download/", views.project_download, name="project_download"),
    path("projects/<int:pk>/captions/", views.project_captions, name="project_captions"),
    path("projects/<int:pk>/video/", views.project_video, name="project_video"),
    path("projects/<int:pk>/captions/<int:number>/edit/", views.caption_edit, name="caption_edit"),
]