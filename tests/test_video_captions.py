"""
Tests for showing the captions on the video and jumping to a problem (US-13).
"""

import pytest
from django.contrib.staticfiles import finders
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from hypothesis import given
from hypothesis import strategies as st
from pytest_django.asserts import assertContains

from accounts.models import User
from captions.models import Project
from core.parser import parse_srt, to_ms
from core.webvtt import to_webvtt, vtt_timestamp

SRT = "1\n00:01:12,000 --> 00:01:14,500\nHello\nthere\n"


# The WebVTT file (pure Python, no Django)


def test_webvtt_file_has_header_and_full_stops():  # US-13 AC1
    captions = parse_srt(SRT).captions

    assert to_webvtt(captions) == "WEBVTT\n\n1\n00:01:12.000 --> 00:01:14.500\nHello\nthere\n"


def test_no_captions_is_still_a_valid_webvtt_file():  # US-13
    assert to_webvtt([]) == "WEBVTT\n"


@given(st.integers(min_value=0, max_value=100 * 3_600_000 - 1))
def test_vtt_timestamp_reads_back_as_the_same_time(ms):  # US-13, property test
    assert to_ms(vtt_timestamp(ms)) == ms


# The app


@pytest.fixture(autouse=True)
def media_in_temp_folder(settings, tmp_path):
    """Save test uploads in a throwaway folder, never the real media folder."""
    settings.MEDIA_ROOT = tmp_path


@pytest.fixture
def maya(db):
    """An editor."""
    return User.objects.create_user(username="maya", password="a-long-test-password")


@pytest.fixture
def sam(db):
    """A reviewer."""
    return User.objects.create_user(
        username="sam", password="a-long-test-password", role=User.Role.REVIEWER
    )


def make_project(owner, status=Project.Status.DRAFT, srt=SRT):
    return Project.objects.create(
        owner=owner,
        name="Week 1 lecture",
        status=status,
        video=SimpleUploadedFile("clip.mp4", b"\x00" * 100),
        captions=SimpleUploadedFile("clip.srt", srt.encode()),
    )


def test_owner_gets_the_captions_as_webvtt(client, maya):  # US-13 AC1
    project = make_project(maya)
    client.force_login(maya)

    response = client.get(reverse("project_captions", args=[project.pk]))

    assert response["Content-Type"].startswith("text/vtt")
    assert response.content.decode().startswith("WEBVTT")


def test_video_shows_the_captions(client, maya):  # US-13 AC1
    project = make_project(maya)
    client.force_login(maya)

    page = client.get(reverse("project_detail", args=[project.pk]))

    assertContains(page, "<track")
    assertContains(page, reverse("project_captions", args=[project.pk]))


def test_each_problem_has_a_button_with_its_start_time(client, maya):  # US-13 AC1 and AC2
    too_long = "1\n00:01:12,000 --> 00:01:14,000\n" + "c" * 45 + "\n"
    project = make_project(maya, srt=too_long)
    client.force_login(maya)

    page = client.get(reverse("project_detail", args=[project.pk]))

    assertContains(page, 'data-start-ms="72000"')
    assertContains(page, '<button type="button"')
    assertContains(page, "js/player.js")


def test_jump_script_file_exists():  # US-13: the page links to it, so it must be there
    assert finders.find("js/player.js") is not None

def test_someone_else_cannot_get_the_captions(client, maya, sam):  # US-02 AC2
    project = make_project(maya)
    client.force_login(sam)

    assert client.get(reverse("project_captions", args=[project.pk])).status_code == 403


def test_reviewer_sees_captions_on_a_project_in_review(client, maya, sam):  # US-13, US-16
    project = make_project(maya, status=Project.Status.IN_REVIEW)
    client.force_login(sam)

    response = client.get(reverse("project_captions", args=[project.pk]))

    assert response.status_code == 200
    assertContains(client.get(reverse("project_review", args=[project.pk])), "<track")


# The video, sent in parts so the browser can jump (US-13)

VIDEO = bytes(range(100))  # 100 bytes, each one different, so we can see which part came back


def make_video_project(owner):
    return Project.objects.create(
        owner=owner,
        name="Week 1 lecture",
        video=SimpleUploadedFile("clip.mp4", VIDEO),
        captions=SimpleUploadedFile("clip.srt", SRT.encode()),
    )


def test_browser_can_ask_for_part_of_the_video(client, maya):  # US-13 AC1
    project = make_video_project(maya)
    client.force_login(maya)

    response = client.get(reverse("project_video", args=[project.pk]), HTTP_RANGE="bytes=10-19")

    assert response.status_code == 206
    assert response.content == VIDEO[10:20]
    assert response["Content-Range"] == "bytes 10-19/100"


def test_whole_video_says_it_can_be_sent_in_parts(client, maya):  # US-03 AC2, US-13
    project = make_video_project(maya)
    client.force_login(maya)

    response = client.get(reverse("project_video", args=[project.pk]))

    assert response.status_code == 200
    assert response["Accept-Ranges"] == "bytes"
    assert b"".join(response.streaming_content) == VIDEO


def test_part_past_the_end_is_refused(client, maya):  # US-13
    project = make_video_project(maya)
    client.force_login(maya)

    response = client.get(reverse("project_video", args=[project.pk]), HTTP_RANGE="bytes=500-")

    assert response.status_code == 416


def test_someone_else_cannot_watch_the_video(client, maya, sam):  # US-02 AC2
    project = make_video_project(maya)
    client.force_login(sam)

    assert client.get(reverse("project_video", args=[project.pk])).status_code == 403