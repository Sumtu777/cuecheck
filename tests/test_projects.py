"""
test for crateing project and uploading files (US-03, US-04)

"""

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from pytest_django.asserts import assertContains, assertNotContains, assertRedirects

from accounts.models import User
from captions.forms import MAX_VIDEO_BYTES
from captions.models import Project

SRT = b"1\n00:00:01,000 --> 00:00:02,000\nHello\n"

@pytest.fixture(autouse=True)
def media_in_temp_folder(settings,tmp_path):
    """
    save test upload in temp folder

    """
    settings.MEDIA_ROOT = tmp_path

@pytest.fixture
def maya(db):
    return User.objects.create_user(username="maya", password="a-long-test-password")


@pytest.fixture
def logged_in(client, maya):
    client.force_login(maya)
    return client

@pytest.fixture

def jordans_project(db):
    """
    project belong to diffrent editor

    """
    jordan = User.objects.create_user(username="jordan", password="another_long_password")
    return Project.objects.create(owner=jordan, name="Secret film", video="v.mp4", captions="c.srt")

def make_video(name="clip.mp4", size=1000):
    return SimpleUploadedFile(name, b"\x00" * size, content_type="video/mp4")

def make_captions(name="clip.srt", content=SRT):
    return SimpleUploadedFile(name, content, content_type="text/plain")


def upload(client, video_file=None, caption_file = None):
    """
    send a new-project form, with good file
    unless test make change it

    """
    return client.post(
        reverse("project_create"),
        {
            "name": "Week 1 lecture",
            "video": video_file or make_video(),
            "captions": caption_file or make_captions(),
        },
    )

# US-03: CREATE A PROJECT AND UPLOAD FILES

def test_upload_adds_project_to_my_list(logged_in, maya): #US-03 AC1
    response = upload(logged_in)

    project = Project.objects.get()
    assert project.owner == maya
    assert project.video.name.endswith(".mp4")
    assert project.captions.name.endswith(".srt")
    assert project.captions.read() == SRT 
    assertRedirects(response, reverse("project_detail", args=[project.pk]))
    assertContains(logged_in.get(reverse("project_list")), "Week 1 lecture")


def test_vtt_captions_are_accepted(logged_in):  # US-03 AC1
    vtt = b"WEBVTT\n\n00:00:01.000 --> 00:00:02.000\nHello\n"

    upload(logged_in, caption_file=make_captions("clip.vtt", vtt))

    assert Project.objects.count() == 1

def test_project_page_shows_the_video(logged_in):
    upload(logged_in)
    project = Project.objects.get()

    response = logged_in.get(reverse("project_detail", args = [project.pk]))

    assertContains(response, "<video")
    assertContains(response, reverse("project_video", args=[project.pk]))

# only my own projects
# US-01 AC1 "my projects

def test_list_shows_only_my_projects(logged_in, jordans_project):  # US-01 AC1
    response = logged_in.get(reverse("project_list"))

    assertNotContains(response, "Secret film")


def test_someone_elses_project_says_access_denied(logged_in, jordans_project):  # US-02 AC2
    response = logged_in.get(reverse("project_detail", args=[jordans_project.pk]))

    assertContains(response, "Access denied", status_code=403)
    assertNotContains(response, "Secret film", status_code=403)


def test_access_denied_is_logged(logged_in, jordans_project, caplog):  # US-02 AC2
    logged_in.get(reverse("project_detail", args=[jordans_project.pk]))

    assert f"maya tried to open project {jordans_project.pk}" in caplog.text


def test_project_that_does_not_exist_is_not_found(logged_in):
    response = logged_in.get(reverse("project_detail", args=[999]))

    assert response.status_code == 404


def test_new_project_page_needs_login(client):  # US-01 AC3
    response = client.get(reverse("project_create"))

    assertRedirects(response, reverse("login") + "?next=" + reverse("project_create"))

# US-04: clear upload errors


def test_wrong_caption_type_is_rejected(logged_in):  # US-04 AC1
    response = upload(logged_in, caption_file=make_captions("notes.docx"))

    assertContains(response, "Caption files must be .srt or .vtt")
    assert Project.objects.count() == 0


def test_video_limit_is_100_mb():  # US-04 AC2
    assert MAX_VIDEO_BYTES == 100 * 1024 * 1024


def test_video_over_the_limit_is_rejected(logged_in, monkeypatch):  # US-04 AC2
    monkeypatch.setattr("captions.forms.MAX_VIDEO_BYTES", 1000)  # no 100 MB file needed

    response = upload(logged_in, video_file=make_video(size=1001))

    assertContains(response, "Videos must be 100 MB or smaller")
    assert Project.objects.count() == 0


def test_video_exactly_at_the_limit_is_accepted(logged_in, monkeypatch):  # US-04 AC2
    monkeypatch.setattr("captions.forms.MAX_VIDEO_BYTES", 1000)

    upload(logged_in, video_file=make_video(size=1000))

    assert Project.objects.count() == 1


def test_video_must_be_mp4(logged_in):  # US-03 AC1
    response = upload(logged_in, video_file=make_video("clip.mov"))

    assertContains(response, "Videos must be .mp4 files")
    assert Project.objects.count() == 0


def test_caption_file_that_is_not_text_is_rejected(logged_in):  # US-04 AC3
    picture = b"\x89PNG\r\n\x1a\n" + b"\x00" * 100  # a PNG image renamed to .srt

    response = upload(logged_in, caption_file=make_captions("clip.srt", picture))

    assertContains(response, "Caption files must be plain text")
    assert Project.objects.count() == 0



# US-12: the problem list on the project page

TOO_FAST = "1\n00:00:01,000 --> 00:00:03,000\n" + "a" * 25 + "\n" + "b" * 26 + "\n"
TOO_LONG = "2\n00:00:04,000 --> 00:00:07,000\n" + "c" * 45 + "\n"
PROBLEM_SRT = (TOO_FAST + "\n" + TOO_LONG).encode()  # a warning at 1 s, an error at 4 s


def open_project_page(client):
    project = Project.objects.get()
    return client.get(reverse("project_detail", args=[project.pk]))


def test_each_problem_shows_severity_caption_time_and_explanation(logged_in):  # US-12 AC1
    upload(logged_in, caption_file=make_captions(content=PROBLEM_SRT))

    response = open_project_page(logged_in)

    assertContains(response, "Error")
    assertContains(response, "Caption 2")
    assertContains(response, "00:00:04,000")
    assertContains(response, "Line 1 is 45 characters (limit 42)")


def test_errors_are_listed_before_warnings(logged_in):  # US-12 AC2
    upload(logged_in, caption_file=make_captions(content=PROBLEM_SRT))

    page = open_project_page(logged_in).content.decode()

    assert page.index("Line 1 is 45 characters") < page.index("Too fast to read")


def test_clean_captions_say_no_problems_found(logged_in):  # US-12 AC3
    upload(logged_in)

    assertContains(open_project_page(logged_in), "No problems found")


def test_unreadable_lines_are_shown_with_their_line_numbers(logged_in):  # US-06 in the app
    upload(logged_in, caption_file=make_captions(content=b"1\n00:00:01 --> 00:00:02\nHello\n"))

    response = open_project_page(logged_in)

    assertContains(response, "Line 2: timestamp not recognised")
    assertNotContains(response, "No problems found")



# US-15: submit captions for review


def test_new_project_starts_as_draft(logged_in):  # US-15
    upload(logged_in)

    assert Project.objects.get().status == Project.Status.DRAFT


def test_submitting_moves_the_project_to_in_review(logged_in):  # US-15 AC1
    upload(logged_in)
    project = Project.objects.get()

    response = logged_in.post(reverse("project_submit", args=[project.pk]))

    project.refresh_from_db()
    assert project.status == Project.Status.IN_REVIEW
    assertRedirects(response, reverse("project_detail", args=[project.pk]))
    assertContains(logged_in.get(reverse("project_detail", args=[project.pk])), "In review")


def test_captions_in_review_cannot_be_edited_or_submitted_again(logged_in):  # US-15 AC2
    upload(logged_in)
    project = Project.objects.get()
    logged_in.post(reverse("project_submit", args=[project.pk]))
    project.refresh_from_db()

    assert not project.can_be_edited()
    page = logged_in.get(reverse("project_detail", args=[project.pk]))
    assertNotContains(page, "Submit for review")


@pytest.mark.parametrize(
    ("status", "editable"),
    [("draft", True), ("in_review", False), ("changes_requested", True), ("approved", False)],
)
def test_which_statuses_can_be_edited(status, editable):  # US-15 AC2
    assert Project(status=status).can_be_edited() == editable


def test_only_the_owner_can_submit(logged_in, jordans_project):  # US-15, US-02 AC2
    response = logged_in.post(reverse("project_submit", args=[jordans_project.pk]))

    assert response.status_code == 403
    jordans_project.refresh_from_db()
    assert jordans_project.status == Project.Status.DRAFT


def test_submitting_needs_a_form_post(logged_in):  # security: changes only through a form
    upload(logged_in)
    project = Project.objects.get()

    response = logged_in.get(reverse("project_submit", args=[project.pk]))

    assert response.status_code == 405


def test_project_page_shows_each_part_once(logged_in):  # regression: US-17 pasted them twice
    upload(logged_in)

    page = open_project_page(logged_in)

    assertContains(page, "<video", count=1)
    assertContains(page, "Submit for review", count=1)