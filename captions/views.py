import logging

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from core.checks import ERROR, run_all_checks
from core.parser import parse_srt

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
    """One project: its video and every problem in its captions (US-12)."""
    project = get_own_project(request, pk)
    result = parse_srt(project.caption_text())
    problems = run_all_checks(result.captions)
    error_count = len([issue for issue in problems if issue.severity == ERROR])
    context = {
        "project": project,
        "caption_count": len(result.captions),
        "unreadable": result.errors,
        "problems": problems,
        "error_count": error_count,
        "warning_count": len(problems) - error_count,
    }
    return render(request, "captions/project_detail.html", context)



@login_required
@require_POST
def project_submit(request, pk):
    """Send the captions for review (US-15): owner only, from Draft or Changes requested."""
    project = get_own_project(request, pk)
    if project.can_be_edited():
        project.status = Project.Status.IN_REVIEW
        project.save()
    return redirect("project_detail", pk=project.pk)