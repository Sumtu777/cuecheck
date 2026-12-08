# CueCheck design diagrams

GitHub draws these diagrams from the Mermaid code. They match the code on `main` (December 2026).

## 1. Class diagram: the Django models

Who owns what, and what is stored in the database. The video and caption files are stored in `media/`; the database stores their paths.

```mermaid
classDiagram
    direction LR
    class User {
        +username
        +password: hashed
        +role: Role
        +can_review() bool
    }
    class Role {
        <<enumeration>>
        EDITOR
        REVIEWER
        ADMIN
    }
    class Project {
        +name
        +video: file path
        +captions: file path
        +status: Status
        +created_at
        +caption_text() str
        +can_be_edited() bool
    }
    class Status {
        <<enumeration>>
        DRAFT
        IN_REVIEW
        CHANGES_REQUESTED
        APPROVED
    }
    class ReviewDecision {
        +decision: Status
        +comment
        +decided_at
    }
    class CaptionRevision {
        +text
        +created_at
    }
    User "1" --> "0..*" Project : owns
    Project "1" *-- "0..*" ReviewDecision : decisions
    User "1" --> "0..*" ReviewDecision : reviewer
    Project "1" *-- "0..*" CaptionRevision : revisions
    User "1" --> "0..*" CaptionRevision : edited_by
    User ..> Role
    Project ..> Status
```

- Deleting a project deletes its decisions and revisions (`CASCADE`, shown by the filled diamond).
- A user who has made a decision or an edit cannot be deleted (`PROTECT`), so the record of who approved or changed what is kept.
- Each `CaptionRevision` holds the whole caption text after one edit. `caption_text()` returns the newest revision, or the uploaded file if there are no edits, so the original upload is never changed.

## 2. Class diagram: the core (pure Python, no Django)

`core/` knows nothing about the web. It turns caption text into objects, checks them, changes one caption in the text, and writes WebVTT. That is why it can be tested on its own.

```mermaid
classDiagram
    direction LR
    class Caption {
        <<dataclass>>
        +number: int
        +start_ms: int
        +end_ms: int
        +lines: tuple
        +line_no: int
    }
    class ParseError {
        <<dataclass>>
        +line_no: int or None
        +message: str
    }
    class ParseResult {
        <<dataclass>>
        +captions: list
        +errors: list
    }
    class Issue {
        <<dataclass>>
        +caption_number: int
        +start_ms: int
        +severity: str
        +message: str
    }
    class parser {
        <<module>>
        +parse_srt(text) ParseResult
        +to_ms(timestamp) int
        +format_timestamp(ms) str
    }
    class checks {
        <<module>>
        +run_all_checks(captions) list
    }
    class webvtt {
        <<module>>
        +to_webvtt(captions) str
    }
    class editing {
        <<module>>
        +replace_caption(text, caption, start_ms, end_ms, lines) str
    }
    ParseResult "1" *-- "0..*" Caption
    ParseResult "1" *-- "0..*" ParseError
    parser ..> ParseResult : creates
    checks ..> Caption : reads
    checks ..> Issue : creates
    webvtt ..> Caption : reads
    editing ..> Caption : reads
```

## 3. Sequence diagram: jump to a problem (US-13)

What happens, in order, when an editor opens a project and clicks a problem's time.

```mermaid
sequenceDiagram
    actor Editor
    participant Browser
    participant Views as Django views
    participant Core as core
    participant Store as Database and media

    Editor->>Browser: Open the project page
    Browser->>Views: GET /projects/5/
    Views->>Store: Load project 5
    alt not the owner
        Views-->>Browser: 403 Access denied (attempt logged)
    else the owner
        Views->>Core: parse_srt, then run_all_checks
        Core-->>Views: captions and problems
        Views-->>Browser: HTML: video, caption track, problem buttons
    end
    Browser->>Views: GET /projects/5/captions/
    Views->>Core: to_webvtt(captions)
    Views-->>Browser: WebVTT file
    Browser->>Views: GET /projects/5/video/ (Range: bytes=0-)
    Views-->>Browser: 206 Partial Content (at most 1 MB)
    Editor->>Browser: Click 00:01:12,000 (or Tab to it and press Enter)
    Browser->>Browser: player.js sets currentTime to 72 seconds
    Browser->>Views: GET /projects/5/video/ (Range: the part at 1:12)
    Views-->>Browser: 206 Partial Content
    Browser-->>Editor: Video at 1:12 with the caption shown
```

## 4. Activity diagram: from upload to approved captions

Who does what. The swimlanes are the editor, CueCheck and the reviewer.

```mermaid
flowchart TD
    subgraph Editor
        A([Start]) --> B[Upload video and caption file]
        F{"Any errors to fix?"}
        G[Edit the caption in CueCheck, saved as a new revision]
        H[Submit for review]
        P[Download the approved SRT] --> Z([End])
    end
    subgraph CueCheck
        C{"Files valid?<br>.mp4 up to 100 MB,<br>UTF-8 .srt or .vtt"}
        D[Show what is wrong]
        E[Read the captions, run every check, show the problem list]
        I[Status becomes In review]
    end
    subgraph Reviewer
        J[Watch with captions and read the problem list]
        K{"Decision"}
        L[Approve: status Approved, decision logged]
        M[Request changes with a comment: status Changes requested, decision logged]
    end
    B --> C
    C -- no --> D --> B
    C -- yes --> E --> F
    F -- yes --> G --> E
    F -- no --> H --> I --> J --> K
    K -- approve --> L --> P
    K -- request changes --> M --> G
```

After an edit, CueCheck runs every check again, so the editor sees straight away whether the problem has gone.

## 5. State diagram: a project's status

The only allowed changes of `Project.status`. The code enforces them: `can_be_edited()` allows editing and submitting only in Draft or Changes requested, and `get_project_to_review()` allows a decision only while In review.

```mermaid
stateDiagram-v2
    [*] --> Draft : editor uploads
    Draft --> Draft : editor edits a caption
    Draft --> InReview : editor submits
    InReview --> Approved : reviewer approves
    InReview --> ChangesRequested : reviewer requests changes, with a comment
    ChangesRequested --> ChangesRequested : editor edits a caption
    ChangesRequested --> InReview : editor submits again
    Approved --> [*] : editor downloads the SRT
```