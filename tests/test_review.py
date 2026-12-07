"""

Tests for reviewing captions (US-16) and for what each role may do (US-02).

"""

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from pytest_django.asserts import assertContains, assertNotContains

from accounts.models import User
from captions.models import Project, ReviewDecision
from core.parser import parse_srt

SRT = b"1\n00:00:01,000 --> 00:00:02,000\nHello\n"


@pytest.fixture(autouse=True)
def media_in_temp_folder(settings, tmp_path):
    """
    Save test uploads in a throwaway folder, never the real media folder.
    """
    settings.MEDIA_ROOT = tmp_path


@pytest.fixture
def maya(db):
    """An editor."""
    return User.objects.create_user(username="maya", password="a-long-test-password")


@pytest.fixture
def sam(db):
    """
    A reviewer: an admin has set their role (US-02 AC1).
    
    """
    return User.objects.create_user(
        username="sam", password="a-long-test-password", role=User.Role.REVIEWER
    )


def make_project(owner, status=Project.Status.IN_REVIEW):
    return Project.objects.create(
        owner=owner,
        name="Week 1 lecture",
        status=status,
        video=SimpleUploadedFile("clip.mp4", b"\x00" * 100),
        captions=SimpleUploadedFile("clip.srt", SRT),
    )


def review(client, project, decision, comment=""):
    url = reverse("project_review", args=[project.pk])
    return client.post(url, {"decision": decision, "comment": comment})


# Reviewers see what is waiting (US-15 AC1)


def test_reviewer_sees_projects_waiting_for_review(client, maya, sam):  # US-15 AC1
    make_project(maya)
    client.force_login(sam)

    assertContains(client.get(reverse("review_list")), "Week 1 lecture")


def test_editor_cannot_open_the_review_list(client, maya):  # US-02 AC3
    client.force_login(maya)

    assert client.get(reverse("review_list")).status_code == 403


# US-16: approve or request changes


def test_approving_is_logged_with_name_and_time(client, maya, sam):  # US-16 AC1
    project = make_project(maya)
    client.force_login(sam)

    review(client, project, "approved")

    project.refresh_from_db()
    assert project.status == Project.Status.APPROVED
    decision = ReviewDecision.objects.get()
    assert decision.reviewer == sam
    assert decision.decided_at is not None


def test_requesting_changes_shows_the_comment_to_the_editor(client, maya, sam):  # US-16 AC2
    project = make_project(maya)
    client.force_login(sam)

    review(client, project, "changes_requested", "Caption 3 is too long")

    project.refresh_from_db()
    assert project.status == Project.Status.CHANGES_REQUESTED
    client.force_login(maya)
    page = client.get(reverse("project_detail", args=[project.pk]))
    assertContains(page, "Changes requested by sam")
    assertContains(page, "Caption 3 is too long")


def test_requesting_changes_needs_a_comment(client, maya, sam):  # US-16 AC2
    project = make_project(maya)
    client.force_login(sam)

    response = review(client, project, "changes_requested", "")

    assertContains(response, "Say what needs to change")
    project.refresh_from_db()
    assert project.status == Project.Status.IN_REVIEW


def test_reviewer_cannot_approve_their_own_captions(client, sam):  # US-16 AC3
    project = make_project(sam)
    client.force_login(sam)

    response = review(client, project, "approved")

    assert response.status_code == 403
    project.refresh_from_db()
    assert project.status == Project.Status.IN_REVIEW


# US-02: editors never approve


def test_editor_sees_no_approve_option(client, maya):  # US-02 AC3
    project = make_project(maya)
    client.force_login(maya)

    assertNotContains(client.get(reverse("project_detail", args=[project.pk])), "Approve")


def test_direct_approve_request_from_an_editor_is_refused(client, maya, caplog):  # US-02 AC3
    jordan = User.objects.create_user(username="jordan", password="another-long-password")
    project = make_project(jordan)
    client.force_login(maya)

    response = review(client, project, "approved")

    assert response.status_code == 403
    project.refresh_from_db()
    assert project.status == Project.Status.IN_REVIEW
    assert f"maya tried to review project {project.pk}" in caplog.text


def test_only_projects_in_review_can_be_reviewed(client, maya, sam):  # US-16
    project = make_project(maya, status=Project.Status.DRAFT)
    client.force_login(sam)

    assert review(client, project, "approved").status_code == 403


    

# US-17: download approved captions


def test_approved_captions_download_as_valid_srt(client, maya):  # US-17 AC1
    project = make_project(maya, status=Project.Status.APPROVED)
    client.force_login(maya)

    response = client.get(reverse("project_download", args=[project.pk]))

    downloaded = b"".join(response.streaming_content).decode()
    assert response["Content-Disposition"].startswith("attachment")
    assert parse_srt(downloaded).errors == []
    assert parse_srt(downloaded).captions == parse_srt(SRT.decode()).captions


def test_approved_project_offers_the_download(client, maya):  # US-17 AC1
    project = make_project(maya, status=Project.Status.APPROVED)
    client.force_login(maya)

    assertContains(client.get(reverse("project_detail", args=[project.pk])), "Download SRT")


def test_download_is_not_offered_before_approval(client, maya):  # US-17 AC2
    project = make_project(maya, status=Project.Status.IN_REVIEW)
    client.force_login(maya)

    assertNotContains(client.get(reverse("project_detail", args=[project.pk])), "Download")


def test_direct_download_before_approval_is_refused(client, maya):  # US-17 AC2
    project = make_project(maya, status=Project.Status.DRAFT)
    client.force_login(maya)

    assert client.get(reverse("project_download", args=[project.pk])).status_code == 403


def test_someone_else_cannot_download(client, maya, sam):  # US-17, US-02 AC2
    project = make_project(maya, status=Project.Status.APPROVED)
    client.force_login(sam)

    assert client.get(reverse("project_download", args=[project.pk])).status_code == 403