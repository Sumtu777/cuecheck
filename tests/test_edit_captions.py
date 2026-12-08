"""
Tests for editing a caption and checking again (US-14).
"""

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from pytest_django.asserts import assertContains, assertNotContains, assertRedirects

from accounts.models import User
from captions.models import CaptionRevision, Project
from core.editing import replace_caption
from core.parser import parse_srt

LONG_LINE = "c" * 45  # 3 characters over the 42 limit
SRT = (
    "1\n00:00:01,000 --> 00:00:03,000\nHello\n\n"
    "2\n00:00:04,000 --> 00:00:07,000\n" + LONG_LINE + "\n"
)


# Changing one caption in the file text (pure Python, no Django)


def test_replace_caption_changes_only_that_caption():  # US-14 AC1
    caption = parse_srt(SRT).captions[1]

    new_text = replace_caption(SRT, caption, 4000, 6500, ["Shorter now"])

    assert new_text == (
        "1\n00:00:01,000 --> 00:00:03,000\nHello\n\n"
        "2\n00:00:04,000 --> 00:00:06,500\nShorter now\n"
    )


def test_replace_caption_keeps_parts_it_could_not_read():  # US-14, US-06: nothing is lost
    text = "1\n00:00:01,000 --> 00:00:02,000\nHello\n\nnot a caption\n\n" + SRT.split("\n\n")[1]
    caption = parse_srt(text).captions[0]

    new_text = replace_caption(text, caption, 1000, 2000, ["Hi"])

    assert "not a caption" in new_text
    assert parse_srt(new_text).captions[0].lines == ("Hi",)


# The app


@pytest.fixture(autouse=True)
def media_in_temp_folder(settings, tmp_path):
    """Save test uploads in a throwaway folder, never the real media folder."""
    settings.MEDIA_ROOT = tmp_path


@pytest.fixture
def maya(db):
    """An editor."""
    return User.objects.create_user(username="maya", password="a-long-test-password")


def make_project(owner, status=Project.Status.DRAFT):
    return Project.objects.create(
        owner=owner,
        name="Week 1 lecture",
        status=status,
        video=SimpleUploadedFile("clip.mp4", b"\x00" * 100),
        captions=SimpleUploadedFile("clip.srt", SRT.encode()),
    )


def edit_url(project, number=2):
    return reverse("caption_edit", args=[project.pk, number])


def save(client, project, start="00:00:04,000", end="00:00:06,500", text="Shorter now"):
    return client.post(edit_url(project), {"start": start, "end": end, "text": text})


def test_edit_page_shows_the_caption_as_it_is_now(client, maya):  # US-14
    project = make_project(maya)
    client.force_login(maya)

    page = client.get(edit_url(project))

    assertContains(page, "00:00:04,000")
    assertContains(page, "00:00:07,000")
    assertContains(page, LONG_LINE)


def test_saving_stores_a_new_revision(client, maya):  # US-14 AC1
    project = make_project(maya)
    client.force_login(maya)

    save(client, project)

    revision = CaptionRevision.objects.get()
    assert revision.edited_by == maya
    assert "Shorter now" in revision.text
    assert project.captions.read() == SRT.encode()  # the original upload is kept


def test_saving_shows_the_updated_problem_list(client, maya):  # US-14 AC2
    project = make_project(maya)
    client.force_login(maya)
    assertContains(client.get(reverse("project_detail", args=[project.pk])), "Line 1 is 45")

    response = save(client, project)

    assertRedirects(response, reverse("project_detail", args=[project.pk]))
    page = client.get(reverse("project_detail", args=[project.pk]))
    assertNotContains(page, "Line 1 is 45")
    assertContains(page, "No problems found")


def test_end_before_start_is_refused(client, maya):  # US-14 AC3
    project = make_project(maya)
    client.force_login(maya)

    response = save(client, project, start="00:00:06,000", end="00:00:05,000")

    assertContains(response, "End time is before the start time")
    assert CaptionRevision.objects.count() == 0


def test_times_must_be_written_like_srt(client, maya):  # US-14 AC3
    project = make_project(maya)
    client.force_login(maya)

    response = save(client, project, start="1:12")

    assertContains(response, "Write the time like 00:01:12,000")
    assert CaptionRevision.objects.count() == 0


def test_problem_list_links_to_the_edit_page(client, maya):  # US-14
    project = make_project(maya)
    client.force_login(maya)

    assertContains(client.get(reverse("project_detail", args=[project.pk])), edit_url(project))


def test_captions_in_review_cannot_be_edited(client, maya):  # US-15 AC2
    project = make_project(maya, status=Project.Status.IN_REVIEW)
    client.force_login(maya)

    assert client.get(edit_url(project)).status_code == 403
    assert save(client, project).status_code == 403
    assert CaptionRevision.objects.count() == 0
    assertNotContains(client.get(reverse("project_detail", args=[project.pk])), edit_url(project))


def test_someone_else_cannot_edit(client, maya):  # US-02 AC2
    project = make_project(maya)
    jordan = User.objects.create_user(username="jordan", password="another-long-password")
    client.force_login(jordan)

    assert save(client, project).status_code == 403
    assert CaptionRevision.objects.count() == 0


def test_caption_that_does_not_exist_is_not_found(client, maya):  # US-14
    project = make_project(maya)
    client.force_login(maya)

    assert client.get(reverse("caption_edit", args=[project.pk, 99])).status_code == 404


def test_download_gives_the_latest_revision(client, maya):  # US-14 with US-17
    project = make_project(maya)
    client.force_login(maya)
    save(client, project)
    project.status = Project.Status.APPROVED
    project.save()

    response = client.get(reverse("project_download", args=[project.pk]))

    assert "Shorter now" in b"".join(response.streaming_content).decode()