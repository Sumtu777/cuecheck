"""
Tests for the site's look and its accessibility basics (NFR-01: WCAG 2.1 AA).
"""

from django.contrib.staticfiles import finders
from django.urls import reverse
from pytest_django.asserts import assertContains


def test_stylesheet_file_exists():  # the pages link to it, so it must be there
    assert finders.find("css/site.css") is not None


def test_pages_use_the_stylesheet(client):
    assertContains(client.get(reverse("login")), "css/site.css")


def test_keyboard_users_can_skip_to_the_main_content(client):  # WCAG 2.4.1
    page = client.get(reverse("login"))

    assertContains(page, 'href="#main"')
    assertContains(page, 'id="main"')