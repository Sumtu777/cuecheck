# User stories: Must-haves

Each story follows the Lecture 3 format: *As a [role], I want [goal], so that [benefit]*. Each acceptance criterion is written as *Given / When / Then* and becomes at least one automated test.

**Roles**
- **Editor:** uploads and fixes captions. Personas: student filmmaker, lecturer.
- **Reviewer:** approves captions before they are published. Persona: accessibility officer.
- **Admin:** manages users and roles.

**Default rule profile**, based on Netflix's English subtitle rules:
- Line length: 42 characters at most.
- Lines: 2 at most per caption.
- Reading speed: 17 characters per second at most, counting spaces but not line breaks.
- Display time: at least 5/6 of a second (833 ms) and at most 7 seconds.
- Gap between captions: at least 80 ms. This is our assumption (2 frames at the UK frame rate of 25 fps).

The limits are configurable, so later profiles can change them.

**Estimates** are story points, which measure effort relative to other stories rather than hours: 1 = trivial, 2 = small, 3 = medium, 5 = large. Anything bigger than 5 gets split.

---

## US-01 Log in to my own account
**Story:** As an editor, I want to log in with my own account, so that my caption projects stay private.

**Acceptance criteria**
- [ ] Given I have an account, when I enter the correct username and password, then I see my projects.
- [ ] Given I enter a wrong password, when I submit, then I see "Username or password is incorrect" and I am not logged in.
- [ ] Given I am not logged in, when I open any project page, then I am sent to the login page.
- [ ] Given I am logged in, when I press Log out, then I am back on the login page.

**Priority:** Must · **Estimate:** 2 · **Traces to:** FR-01 · **Sprint:** 2

## US-02 Give each user a role
**Story:** As an admin, I want to give each user the editor, reviewer or admin role, so that people can only do what their job needs.

**Acceptance criteria**
- [ ] Given I am an admin, when I set a user's role to reviewer, then that user can approve captions.
- [ ] Given I am an editor, when I open another editor's project by its web address, then I see "Access denied" and the attempt is logged.
- [ ] Given I am an editor, when I view my captions, then no approve option is shown, and a direct approve request is refused.

**Priority:** Must · **Estimate:** 3 · **Traces to:** FR-02 · **Sprint:** 2

## US-03 Create a project and upload files
**Story:** As an editor, I want to create a project and upload a video and its caption file, so that I can check them together.

**Acceptance criteria**
- [ ] Given I am logged in, when I upload an MP4 video of 100 MB or less and an .srt or .vtt caption file, then the project appears in my list with both files.
- [ ] Given a project exists, when I open it, then the video plays in the browser.

**Priority:** Must · **Estimate:** 3 · **Traces to:** FR-03 · **Sprint:** 2

## US-04 Clear upload errors
**Story:** As an editor, I want to be told clearly when a file is the wrong type or too large, so that I know what to fix.

**Acceptance criteria**
- [ ] Given I upload a .docx file as captions, when I submit, then I see "Caption files must be .srt or .vtt" and nothing is saved.
- [ ] Given I upload a video larger than 100 MB, when I submit, then I see "Videos must be 100 MB or smaller" and nothing is saved.
- [ ] Given a file named .srt that is not text, when I upload it, then it is rejected, because the content is checked as well as the file extension.

**Priority:** Must · **Estimate:** 2 · **Traces to:** FR-04 · **Sprint:** 2

## US-05 Read SRT and WebVTT files
**Story:** As an editor, I want CueCheck to read my SRT or WebVTT caption file, so that it can check every caption.

**Acceptance criteria**
- [ ] Given a valid SRT file with 120 captions, when I upload it, then CueCheck shows 120 captions with the correct start time, end time and text.
- [ ] Given a valid WebVTT file, when I upload it, then every caption is read correctly.(Cut this release: see the change log.)
- [ ] Given a file with Windows line endings or a byte-order mark at the start, when I upload it, then it is read correctly.

**Priority:** Must · **Estimate:** 5 · **Traces to:** FR-05 · **Sprint:** 2

## US-06 Line numbers for broken entries
**Story:** As an editor, I want broken caption entries reported with their line numbers, so that I can find and fix them quickly.

**Acceptance criteria**
- [ ] Given an entry with an unreadable timestamp on line 14, when I upload the file, then I see "Line 14: timestamp not recognised", and the other captions still load.
- [ ] Given a caption whose end time is before its start time, when I upload the file, then it is reported with its line number.
- [ ] Given an empty file, when I upload it, then I see "This file has no captions".

**Priority:** Must · **Estimate:** 3 · **Traces to:** FR-06 · **Sprint:** 2

## US-07 Flag captions that are too fast to read
**Story:** As an editor, I want captions that are too fast to read to be flagged, so that viewers have time to read them.

**Acceptance criteria**
- [ ] Given a caption of 51 characters shown for 2 seconds (25.5 characters per second), when the checks run, then it is flagged: "Too fast to read: 25.5 characters per second (limit 17)".
- [ ] Given a caption of 34 characters shown for 2 seconds (exactly 17 characters per second), when the checks run, then it is not flagged.

**Priority:** Must · **Estimate:** 3 · **Traces to:** FR-07 · **Sprint:** 3 · **Note:** the first check, written by the lead developer as the pattern for the others.

## US-08 Flag lines that are too long
**Story:** As an editor, I want lines longer than the limit to be flagged, so that captions fit on screen.

**Acceptance criteria**
- [ ] Given a caption whose second line is 43 characters, when the checks run, then it is flagged: "Line 2 is 43 characters (limit 42)".
- [ ] Given a line of exactly 42 characters, when the checks run, then it is not flagged.

**Priority:** Must · **Estimate:** 2 · **Traces to:** FR-08 · **Sprint:** 3

## US-09 Flag captions with too many lines
**Story:** As an editor, I want captions with too many lines to be flagged, so that they don't cover too much of the picture.

**Acceptance criteria**
- [ ] Given a caption with 3 lines, when the checks run, then it is flagged: "3 lines (limit 2)".
- [ ] Given a caption with 2 lines, when the checks run, then it is not flagged.

**Priority:** Must · **Estimate:** 1 · **Traces to:** FR-09 · **Sprint:** 3 · **Suggested owner:** Product Owner, in a pairing session

## US-10 Flag captions on screen too briefly or too long
**Story:** As an editor, I want captions shown too briefly or for too long to be flagged, so that viewers can read them and they don't linger.

**Acceptance criteria**
- [ ] Given a caption shown for 500 ms, when the checks run, then it is flagged: "On screen too briefly: 0.5 s (minimum 0.833 s)".
- [ ] Given a caption shown for exactly 833 ms, when the checks run, then it is not flagged.
- [ ] Given a caption shown for 7.5 seconds, when the checks run, then it is flagged: "On screen too long: 7.5 s (maximum 7 s)".

**Priority:** Must · **Estimate:** 2 · **Traces to:** FR-10 · **Sprint:** 3 · **Suggested owner:** Scrum Master, in a pairing session

## US-11 Flag overlapping, out-of-order and crowded captions
**Story:** As an editor, I want overlapping, out-of-order and too-close captions to be flagged, so that captions never clash on screen.

**Acceptance criteria**
- [ ] Given caption 5 ends after caption 6 starts, when the checks run, then both are flagged as overlapping.
- [ ] Given caption 8 starts before caption 7, when the checks run, then caption 8 is flagged as out of order.
- [ ] Given a gap of 40 ms between two captions, when the checks run, then the second is flagged: "Gap of 40 ms (minimum 80 ms)".

**Priority:** Must · **Estimate:** 3 · **Traces to:** FR-11 · **Sprint:** 3

## US-12 See every problem in one list
**Story:** As an editor, I want a list of every problem with its severity, time and a plain-English explanation, so that I know what to fix first.

**Acceptance criteria**
- [ ] Given the checks found problems, when I open the problem list, then each problem shows its severity (error or warning), caption number, start time and explanation.
- [ ] Given the checks found problems, when I open the problem list, then errors are listed first, then warnings, each in time order.
- [ ] Given the checks found no problems, when I open the problem list, then I see "No problems found".

**Priority:** Must · **Estimate:** 3 · **Traces to:** FR-12 · **Sprint:** 3

## US-13 Jump to the problem in the video
**Story:** As an editor, I want to click a problem and have the video jump to that moment with the caption showing, so that I can see the problem in context.

**Acceptance criteria**
- [ ] Given a problem at 00:01:12, when I click it, then the video moves to 00:01:12 and the caption is shown on the video.
- [ ] Given I use only a keyboard, when I tab to a problem and press Enter, then the video jumps in the same way.

**Priority:** Must · **Estimate:** 5 · **Traces to:** FR-13 · **Sprint:** 4
Moved to Could-have on 27 November 2026; brought back on 7 December 2026 (see the change log).
## US-14 Edit a caption and check again
**Story:** As an editor, I want to edit a caption's text and timing and run the checks again, so that I can confirm the problem is fixed.

**Acceptance criteria**
- [ ] Given a flagged caption, when I change its text or times and save, then the change is stored as a new revision.
- [ ] Given I have changed a caption, when I save, then the checks run again, the problem list updates and fixed problems disappear.
- [ ] Given I enter an end time before the start time, when I save, then I see an error and the change is not saved.

**Priority:** Must · **Estimate:** 5 · **Traces to:** FR-14 · **Sprint:** 4
Removed from scope in early December; brought back on 7–8 December 2026 (see the change log).
## US-15 Submit captions for review
**Story:** As an editor, I want to submit my captions for review, so that a second person checks them before they are published.

**Acceptance criteria**
- [ ] Given captions in Draft, when I submit them, then their status becomes "In review" and reviewers can see them.
- [ ] Given captions are In review, when I try to edit them, then editing is blocked until they are sent back.

**Priority:** Must · **Estimate:** 2 · **Traces to:** FR-15 · **Sprint:** 4

## US-16 Approve captions or request changes
**Story:** As a reviewer, I want to approve captions or send them back with a comment, so that only checked captions are published.

**Acceptance criteria**
- [ ] Given captions In review, when I approve them, then their status becomes "Approved" and the decision is logged with my name and the time.
- [ ] Given captions In review, when I request changes with a comment, then their status becomes "Changes requested" and the editor sees my comment.
- [ ] Given I uploaded the captions myself, when I try to approve them, then I am not allowed to.

**Priority:** Must · **Estimate:** 3 · **Traces to:** FR-16 · **Sprint:** 4

## US-17 Download approved captions
**Story:** As an editor, I want to download approved captions as SRT or WebVTT, so that I can publish them with my video.
**Note:** WebVTT download cut this release; SRT only.
**Acceptance criteria**
- [ ] Given approved captions, when I download them as SRT, then the file is valid, and CueCheck reads it back with no changes.
- [ ] Given captions that are not approved, when I open the project, then the download option is not available.

**Priority:** Must · **Estimate:** 2 · **Traces to:** FR-17 · **Sprint:** 4

---

**Totals:** 17 stories, 49 points. Sprint 2: 18 points. Sprint 3: 14 points. Sprint 4: 17 points.

Accessibility (WCAG 2.1 AA) is not a story. It is a non-functional requirement (NFR-01) and part of the Definition of Done, so it applies to every story.
