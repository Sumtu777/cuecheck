import logging

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.text import slugify
from django.views.decorators.http import require_POST

from core.checks import ERROR, run_all_checks
from core.parser import parse_srt

from .forms import ProjectForm, ReviewForm
from .models import Project, ReviewDecision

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

def problem_context(project):
    """What the problem list needs: read the captions and run every check (US-12)."""
    result = parse_srt(project.caption_text())
    problems = run_all_checks(result.captions)
    error_count = len([issue for issue in problems if issue.severity == ERROR])
    return {
        "caption_count": len(result.captions),
        "unreadable": result.errors,
        "problems": problems,
        "error_count": error_count,
        "warning_count": len(problems) - error_count,
    }


@login_required
def project_detail(request, pk):
    """One project: its video and every problem in its captions (US-12)."""
    project = get_own_project(request, pk)
    context = {"project": project, **problem_context(project)}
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




def get_project_to_review(request, pk):
    """A project in review, for a reviewer who did not upload it. Anyone else is refused (US-16)."""
    project = get_object_or_404(Project, pk=pk)
    allowed = (
        request.user.can_review()
        and project.owner != request.user
        and project.status == Project.Status.IN_REVIEW
    )
    if not allowed:
        security_log.warning(
            "Access denied: %s tried to review project %s", request.user.username, pk
        )
        raise PermissionDenied
    return project


@login_required
def review_list(request):
    """Projects waiting for review, for reviewers only (US-15 AC1, US-02)."""
    if not request.user.can_review():
        security_log.warning(
            "Access denied: %s tried to open the review list", request.user.username
        )
        raise PermissionDenied
    projects = Project.objects.filter(status=Project.Status.IN_REVIEW).exclude(owner=request.user)
    return render(request, "captions/review_list.html", {"projects": projects})


@login_required
def project_review(request, pk):
    """Approve the captions, or send them back with a comment (US-16)."""
    project = get_project_to_review(request, pk)
    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            ReviewDecision.objects.create(
                project=project,
                reviewer=request.user,
                decision=form.cleaned_data["decision"],
                comment=form.cleaned_data["comment"],
            )
            project.status = form.cleaned_data["decision"]
            project.save()
            return redirect("review_list")
    else:
        form = ReviewForm()
    context = {"project": project, "form": form, **problem_context(project)}
    return render(request, "captions/project_review.html", context)




@login_required
def project_download(request, pk):
    """Download the captions as an SRT file, once they are approved (US-17)."""
    project = get_own_project(request, pk)
    if project.status != Project.Status.APPROVED:
        security_log.warning(
            "Refused: %s tried to download unapproved project %s", request.user.username, pk
        )
        raise PermissionDenied
    filename = f"{slugify(project.name) or 'captions'}.srt"
    return FileResponse(project.captions.open("rb"), as_attachment=True, filename=filename)