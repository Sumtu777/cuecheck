from django.conf import settings
from django.db import models


class Project(models.Model):
    """
    A video and its caption file, owned by one editor (US-03).
    
    """
    
    
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        IN_REVIEW = "in_review", "In review"
        CHANGES_REQUESTED = "changes_requested", "Changes requested"
        APPROVED = "approved", "Approved"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    video = models.FileField(upload_to="videos/")
    captions = models.FileField(upload_to="captions/")
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)

    class Meta:
        ordering = ["-created_at"]  # newest first

    def __str__(self):
        return self.name

    
    def caption_text(self):
        """The captions as text: the newest edit (US-14), or else the uploaded file (US-04)."""
        latest = self.revisions.first()
        if latest is not None:
            return latest.text
        with self.captions.open("rb") as file:
            return file.read().decode("utf-8")

    
    def can_be_edited(self):
        """Captions can change only before review, or after changes are requested (US-15)."""
        return self.status in (self.Status.DRAFT, self.Status.CHANGES_REQUESTED)



class ReviewDecision(models.Model):
    """A reviewer's decision on a project: the log of who decided what, and when (US-16)."""

    DECISIONS = [
        (Project.Status.APPROVED, "Approve"),
        (Project.Status.CHANGES_REQUESTED, "Request changes"),
    ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="decisions")
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    decision = models.CharField(max_length=20, choices=DECISIONS)
    comment = models.TextField(blank=True)
    decided_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-decided_at"]  # newest first



class CaptionRevision(models.Model):
    """One saved edit of a project's captions: the whole file text after the change (US-14)."""

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="revisions")
    text = models.TextField()
    edited_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]  # newest first