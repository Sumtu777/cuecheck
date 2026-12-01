from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProjectForm
from .models import Project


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
    """One project with its video. Someone else's project gives 404 for now."""
    project = get_object_or_404(Project, pk=pk, owner=request.user)
    return render(request, "captions/project_detail.html", {"project": project})