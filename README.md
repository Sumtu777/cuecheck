# CueCheck

A caption quality assurance application for recorded lectures and student films.

## About

CueCheck is a web-based application developed as part of the Software Engineering group project at Ravensbourne University London. It helps users identify and correct caption quality problems in video content. The application supports editors and reviewers through automated caption checks, editing and an approval workflow.
## Main features

- User authentication with editor, reviewer and administrator roles.
- Upload MP4 videos up to 100 MB and SRT caption files.
- Validation of uploaded file types.
- Automatic checks for caption length, line count, reading speed, display duration, overlaps, ordering and gaps.
- Display caption errors and warnings in chronological order within each severity group.
- Jump to the relevant video timestamp by selecting a caption problem.
- Edit captions, save revisions and automatically rerun quality checks.
- Submit captions for review.
- Allow reviewers to approve captions or request changes with comments.
- Download approved captions in SRT format.

## Technologies

- Python 3.14 – Backend programming language.
- Django 5.2 – Web development framework.
- SQLite – Database management.
- HTML, CSS and JavaScript – User interface.
- pytest and pytest-django – Automated testing.
- Hypothesis – Property-based testing.
- Ruff – Code quality and linting.
- GitHub – Version control and collaboration.
- GitHub Actions – Continuous integration.
- Gitleaks – Detection of exposed secrets.

- ## Group members

| Name | Role | GitHub username |
|---|---|---|
| Disha Jannatul | Product Owner | Your username |
| Tanvirul | Confirm role | Sumtu777 |
| Tonmoy | Confirm role | His username |

## Known limitations

- The application runs locally using the Django development server and is not deployed publicly.
- WebVTT support is incomplete, and caption downloads are available in SRT format only.
- Captions can only be edited individually on a separate editing page.
- Caption revisions are stored, but there is no interface to restore previous revisions.
- The application does not detect spelling mistakes or incorrect spoken words.
- Administrators require staff permissions to access the Django administration panel.
- Usability testing is limited to the project team rather than external users.

- ## Installing and running

Added by Tonmoy.
