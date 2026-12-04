from django import template

from core.parser import format_timestamp

register = template.Library()


@register.filter
def timecode(ms):
    """In a template, {{ issue.start_ms|timecode }} shows 00:00:07,200."""
    return format_timestamp(ms)