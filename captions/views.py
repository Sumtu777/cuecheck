import io
import logging
import re

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.text import slugify
from django.views.decorators.http import require_POST

from core.checks import ERROR, run_all_checks
from core.editing import replace_caption
from core.parser import format_timestamp, parse_srt
from core.webvtt import to_webvtt

from .forms import CaptionForm, ProjectForm, ReviewForm
from .models import CaptionRevision, Project, ReviewDecision

security_log = logging.getLogger("cuecheck.security")

# "bytes=1000-1999" or "bytes=1000-": the part of the video the browser wants (US-13)
RANGE = re.compile(r"bytes=(\d+)-(\d*)")
MAX_PART_BYTES = 1024 * 1024  # 1 MB at most per request, so a big video is never read all at once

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
    srt = io.BytesIO(project.caption_text().encode("utf-8"))  # the newest edit (US-14)
    return FileResponse(srt, as_attachment=True, filename=filename)



def get_project_to_watch(request, pk):
    """The owner can always watch their project. A reviewer can watch one they are reviewing."""
    project = get_object_or_404(Project, pk=pk)
    if project.owner == request.user:
        return project
    return get_project_to_review(request, pk)


@login_required
def project_captions(request, pk):
    """The captions as WebVTT, so the browser can show them on the video (US-13)."""
    project = get_project_to_watch(request, pk)
    captions = parse_srt(project.caption_text()).captions
    return HttpResponse(to_webvtt(captions), content_type="text/vtt; charset=utf-8")


@login_required
def project_video(request, pk):
    """Send the video, in parts when the browser asks, so it can jump to any time (US-13)."""
    project = get_project_to_watch(request, pk)
    size = project.video.size
    match = RANGE.fullmatch(request.headers.get("Range", ""))
    if match is None:
        response = FileResponse(project.video.open("rb"), content_type="video/mp4")
    else:
        start = int(match[1])
        end = int(match[2]) if match[2] else size - 1
        end = min(end, start + MAX_PART_BYTES - 1, size - 1)
        if start > end:
            response = HttpResponse(status=416)  # 416 = that part does not exist
            response["Content-Range"] = f"bytes */{size}"
            return response
        with project.video.open("rb") as video:
            video.seek(start)
            part = video.read(end - start + 1)
        response = HttpResponse(part, status=206, content_type="video/mp4")  # 206 = only a part
        response["Content-Range"] = f"bytes {start}-{end}/{size}"
    response["Accept-Ranges"] = "bytes"
    return response



@login_required
def caption_edit(request, pk, number):
    """Change one caption's times and text, saved as a new revision (US-14)."""
    project = get_own_project(request, pk)
    if not project.can_be_edited():
        security_log.warning(
            "Refused: %s tried to edit project %s while it is %s",
            request.user.username, pk, project.status,
        )
        raise PermissionDenied
    text = project.caption_text()
    captions = parse_srt(text).captions
    if not 1 <= number <= len(captions):
        raise Http404
    caption = captions[number - 1]

    if request.method == "POST":
        form = CaptionForm(request.POST)
        if form.is_valid():
            new_text = replace_caption(
                text, caption, form.cleaned_data["start"], form.cleaned_data["end"],
                form.cleaned_data["text"],
            )
            CaptionRevision.objects.create(project=project, text=new_text, edited_by=request.user)
            return redirect("project_detail", pk=project.pk)
    else:
        form = CaptionForm(initial={
            "start": format_timestamp(caption.start_ms),
            "end": format_timestamp(caption.end_ms),
            "text": "\n".join(caption.lines),
        })
    context = {"project": project, "caption": caption, "form": form}
    return render(request, "captions/caption_edit.html", context)