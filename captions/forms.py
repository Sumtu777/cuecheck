from django import forms

from core.parser import TIMESTAMP, to_ms

from .models import Project, ReviewDecision

MAX_VIDEO_BYTES = 100 * 1024 * 1024  # 100 MB (US-04 AC2)


class ProjectForm(forms.ModelForm):
    """The new-project form, with the upload checks from US-04."""

    class Meta:
        model = Project
        fields = ["name", "video", "captions"]

    def clean_video(self):
        video = self.cleaned_data["video"]
        if not video.name.lower().endswith(".mp4"):
            raise forms.ValidationError("Videos must be .mp4 files")
        if video.size > MAX_VIDEO_BYTES:
            raise forms.ValidationError("Videos must be 100 MB or smaller")
        return video

    def clean_captions(self):
        captions = self.cleaned_data["captions"]
        if not captions.name.lower().endswith((".srt", ".vtt")):
            raise forms.ValidationError("Caption files must be .srt or .vtt")

        # Check the content, not just the name (US-04 AC3).
        try:
            captions.read().decode("utf-8")
        except UnicodeDecodeError:
            raise forms.ValidationError("Caption files must be plain text") from None
        return captions



class ReviewForm(forms.Form):
    """A reviewer's decision, with a comment that is required when asking for changes (US-16)."""

    decision = forms.ChoiceField(choices=ReviewDecision.DECISIONS, widget=forms.RadioSelect)
    comment = forms.CharField(widget=forms.Textarea, required=False)

    def clean(self):
        cleaned = super().clean()
        changes = cleaned.get("decision") == Project.Status.CHANGES_REQUESTED
        if changes and not cleaned.get("comment", "").strip():
            self.add_error("comment", "Say what needs to change")
        return cleaned



def read_time(value):
    """Turn '00:01:12,000' into milliseconds, or refuse anything else (US-14 AC3)."""
    if not TIMESTAMP.fullmatch(value):
        raise forms.ValidationError("Write the time like 00:01:12,000")
    return to_ms(value)


class CaptionForm(forms.Form):
    """One caption's times and text (US-14)."""

    start = forms.CharField(label="Start time")
    end = forms.CharField(label="End time")
    text = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 3}), help_text="One caption line per line"
    )

    def clean_start(self):
        return read_time(self.cleaned_data["start"])

    def clean_end(self):
        return read_time(self.cleaned_data["end"])

    def clean_text(self):
        """Blank lines would split the caption in two, so they are dropped."""
        return [line.strip() for line in self.cleaned_data["text"].splitlines() if line.strip()]

    def clean(self):
        cleaned_data = super().clean()
        start, end = cleaned_data.get("start"), cleaned_data.get("end")
        if start is not None and end is not None and end < start:
            raise forms.ValidationError("End time is before the start time")
        return cleaned_data