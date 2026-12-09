# CueCheck

A caption quality assurance application for recorded lectures and student films.

## About

CueCheck is a web-based application developed for the Software Engineering group project at Ravensbourne University London. It helps editors identify and correct caption quality problems in videos. It also allows reviewers to review, approve or request changes to captions before they are downloaded.

## Main features

- User authentication with editor, reviewer and administrator roles.
- Upload MP4 videos up to 100 MB and SRT caption files.
- Validation of uploaded file types.
- Automatic checks for caption length, line count, reading speed, display duration, overlaps, ordering and gaps.
- Display errors first, followed by warnings, in chronological order within each group.
- Jump to video timestamps by selecting caption problems.
- Edit captions, save revisions and automatically rerun checks.
- Submit projects for review.
- Approve captions or request changes with comments.
- Record review decisions.
- Download approved captions in SRT format.

## Technologies

- Python 3.14
- Django 5.2
- SQLite
- HTML, CSS and JavaScript
- pytest and pytest-django
- Hypothesis
- Ruff
- GitHub
- GitHub Actions
- Gitleaks

## Group members

| Name | Role | GitHub username |
|---|---|---|
| Disha Jannatul | Product Owner | disha131004 |
| Tanvirul | Lead Developer  | Sumtu777 |
| Tonmoy | Scrum master and QA lead | tonmoybanik997 |

## Known limitations

- The application runs locally using the Django development server and is not publicly deployed.
- WebVTT support is incomplete, and downloads are available in SRT format only.
- Captions can only be edited individually on a separate page.
- Previous caption revisions are stored but cannot be restored through the user interface.
- The application does not detect spelling mistakes or incorrect spoken words.
- Administrators require staff permissions to access the Django administration panel.
- Usability evaluation is limited to the project team rather than external users.

## Installing and running

Added by Tonmoy.
