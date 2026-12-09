# CueCheck

CueCheck is a web application that checks video captions against professional quality rules, helps editors fix every problem, and sends the result to a reviewer before it is published.

Ravensbourne University London, Software Engineering (CMS22202) group project, 2026–27.

## About

Auto-generated captions are quick but unreliable: one study of lecture videos found between 2.5 and 13.3 meaning-changing errors per minute (Parton, 2016). Students and lecturers rarely know the professional rules for reading speed, line length and timing, and checking captions by hand means watching the whole video again. CueCheck reads a caption file, lists every caption that breaks a rule in plain English, and jumps the video to each problem so it can be fixed in context. A reviewer then approves the captions or asks for changes, and every decision is recorded.

It is designed for two kinds of user (see [`docs/requirements/personas.md`](docs/requirements/personas.md)):

- **Editors**, such as a film student finishing a graduation film or a lecturer captioning weekly recordings, who upload, check and fix captions.
- **Reviewers**, such as an accessibility officer, who approve captions or send them back with a comment.

## Main features

- Log in with a role: editor, reviewer or admin.
- Upload an MP4 video (up to 100 MB) with an SRT caption file. Wrong files are refused with a clear message.
- Every caption is checked against the rules below.
- One problem list, errors first and then warnings, each in time order.
- Click a problem's time to jump the video there, with the captions shown on the video. This also works with the keyboard.
- Edit a caption's times and text. Every save is kept as a revision, and the checks run again.
- Submit for review. A reviewer approves or requests changes with a comment, and every decision is logged with their name and the time.
- Download approved captions as an SRT file.
- Editors can only open their own projects, and refused attempts are logged.
- Every page works with the keyboard and has a skip link. Lighthouse scores 100 for accessibility.

### The rules

The limits are based on the Netflix English timed text style guide. For reading speed we use the stricter children's limit.

| Check | Limit |
| --- | --- |
| Line length | At most 42 characters per line |
| Number of lines | At most 2 lines per caption |
| Reading speed | At most 17 characters per second |
| Display time | At least 0.833 seconds and at most 7 seconds on screen |
| Neighbouring captions | No overlaps, in time order, and at least 80 ms between captions |

## Technologies

- Python 3.14 and Django 5.2
- SQLite database
- HTML, CSS and a little JavaScript
- pytest, pytest-django and Hypothesis for automated tests
- Ruff for code style
- GitHub Actions for continuous integration: Ruff, a migrations check, the full test suite and a Gitleaks secret scan on every pull request

## Installing and running

These steps are for Windows PowerShell.

### 1. What you need

Python 3.14 and Git.

### 2. Get the code and install it

```powershell
git clone https://github.com/Sumtu777/cuecheck.git
cd cuecheck
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 3. Settings

Copy the example settings file, then make a secret key:

```powershell
copy .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Open `.env` and replace `change-me` with the key the second command printed:

```text
DJANGO_SECRET_KEY='paste-your-key-here'
DJANGO_DEBUG=True
```

**Never commit `.env`.** It holds your secret key. It is already listed in `.gitignore`.

### 4. Database and first account

Every copy of CueCheck starts with an empty database, so accounts made on one computer don't exist on another. These commands build the tables and create an admin account:

```powershell
python manage.py migrate
python manage.py createsuperuser
```

Passwords must be at least 12 characters long.

### 5. Run it

```powershell
python manage.py runserver
```

Open http://127.0.0.1:8000/ and log in.

To try the whole workflow, you need an editor and a reviewer. Log in at http://127.0.0.1:8000/admin/ with your admin account, add two users, and set each one's **Role**: one **Editor** and one **Reviewer**. Then log in as the editor at http://127.0.0.1:8000/accounts/login/ to upload a project.

### 6. Run the tests

```powershell
python -m pytest
python -m ruff check .
```

All 118 tests should pass, and Ruff should report no problems.

## Project structure

| Folder | What it holds |
| --- | --- |
| `core/` | The caption rules in plain Python, with no Django: the parser, the checks, WebVTT conversion and caption editing |
| `accounts/` | Users and roles |
| `captions/` | Projects, uploads, the problem list, editing, review and download |
| `config/` | Django settings and web addresses |
| `templates/`, `static/` | Pages, styles and the jump-to-problem script |
| `tests/` | Automated tests. Each test names the acceptance criterion it proves, such as `# US-10 AC1` |
| `docs/` | Requirements, design, decisions, process and project records |

## Documentation

- User stories and acceptance criteria: [`docs/requirements/user-stories.md`](docs/requirements/user-stories.md)
- Personas: [`docs/requirements/personas.md`](docs/requirements/personas.md)
- Design diagrams: [`docs/design/`](docs/design/)
- Decision records: [`docs/decisions/`](docs/decisions/)
- Definition of Done: [`docs/process/definition-of-done.md`](docs/process/definition-of-done.md)
- Risk register: [`docs/project/risk-register.md`](docs/project/risk-register.md)
- Change log: [`docs/project/change-log.md`](docs/project/change-log.md)
- AI usage log: [`docs/ai-usage-log.md`](docs/ai-usage-log.md)

## Group members

| Name | Role | GitHub username |
| --- | --- | --- |
| Tanvirul Islam Sumtu | Lead developer | [Sumtu777](https://github.com/Sumtu777) |
| Disha [SURNAME] | Product Owner | [disha131004](https://github.com/disha131004) |
| Tonmoy [SURNAME] | Scrum Master and QA | [tonmoybanik997](https://github.com/tonmoybanik997) |

## Known limitations

- Not deployed: it runs on a laptop with Django's development server.
- WebVTT files are only partly supported, and download is SRT only.
- Captions are edited one at a time on a separate page. Old revisions are kept, but there is no screen to restore them yet.
- The checks cover timing and layout, not wrong words, so spelling mistakes still need a person to find them.
- A reading speed just over the limit, such as 17.008 characters per second, is shown rounded as "17.0 (limit 17)", which looks like a pass.
- The Admin role doesn't give access to the `/admin/` site on its own. Staff status must be ticked too.
- Usability was checked by the team, not by real users.

## Credits and references

- Test video: Tears of Steel, (CC) Blender Foundation, mango.blender.org.
- Netflix (no date) *English (USA) Timed Text Style Guide*. Available at: https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977 (Accessed: 8 December 2026).
- Parton, B.S. (2016) 'Video captions for online courses: do YouTube's auto-generated captions meet deaf students' needs?', *Journal of Open, Flexible and Distance Learning*, 20(1), pp. 8–18.
