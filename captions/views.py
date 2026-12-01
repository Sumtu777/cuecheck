import logging

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProjectForm
from .models import Project

security_log = logging.getLogger("cuecheck.security")


def get_own_project(request, pk):
    """The project, but only for its owner. Anyone else is refused and logged (US-02 AC2)."""
    project = get_object_or_404(Project, pk=pk)
    if project.owner != request.user:
        security_log.warning(
            "Access denied: %s tried to open project %s", request.user.username, pk
        )
        raise PermissionDenied
    return project


@login_required
def project_list(request):
    """The editor's own projects, newest first (US-01, US-03)."""
    projects = Project.objects.filter(owner=request.user)
    return render(request, "captions/project_list.html", {"projects": projects})


@login_required
def project_create(request):
    """Upload a video and its captions as a new project (US-03, US-04)."""
    if request.method == "POST":
        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            return redirect("project_detail", pk=project.pk)
    else:
        form = ProjectForm()
    return render(request, "captions/project_form.html", {"form": form})


@login_required
def project_detail(request, pk):
    """One project with its video, for its owner only."""
    project = get_own_project(request, pk)
    return render(request, "captions/project_detail.html", {"project": project})