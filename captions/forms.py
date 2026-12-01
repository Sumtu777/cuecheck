from django import forms

from .models import Project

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