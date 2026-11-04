# Personas

These personas are fictional but grounded in published research and professional guidelines (Lecture 3: "a fictional but realistic representation of a target user group"). Each row says where it comes from. **Assumption** means we have no source yet; the final-week usability test checks these.

A persona is not the same as a UML actor. Maya and Dr Okafor are both **Editors** in the use case diagram, and Jordan is a **Reviewer**.

---

## Maya Hussain: final-year Film student (Editor)

| Area | Details | Evidence |
| --- | --- | --- |
| Goal | Submit her graduation film with captions that meet professional rules, first time | Assumption |
| Context | Aged 21; edits on her own laptop; gets auto-generated captions from her editing software; watches most videos with subtitles on herself | 80% of 18 to 24-year-olds use subtitles some or all of the time (Stagetext, 2021) |
| Constraint | No budget for professional captioning; works to a fixed deadline | Assumption |
| Needs | To see which captions break the rules and why, fix them in context, and export a clean SRT file | Professional rules on reading speed, line length and display time (Netflix Timed Text Style Guide) |
| Frustrations | Auto-captions get names and terms wrong; she doesn't know the professional rules; checking means re-watching the whole film | Auto-captions averaged 7.7 meaning-changing errors per minute (Parton, 2016) |
| **Design implication** | A problem list in plain English, with a click that jumps the video to each problem, and SRT export | US-07 to US-13, US-17 |

## Dr Helen Okafor: Senior Lecturer in Animation (Editor)

| Area | Details | Evidence |
| --- | --- | --- |
| Goal | Publish accurate captions on her weekly lecture recordings without losing an evening each week | Assumption |
| Context | Records two to three hours of lectures a week; the recording tool produces auto-captions | Assumption |
| Constraint | Little time and no captioning training; the university must caption pre-recorded video | WCAG 2.1 success criterion 1.2.2; the Equality Act 2010 anticipatory duty |
| Needs | To find the worst problems fast, rather than watching the whole recording again | Parton (2016): error rates of 2.5 to 13.3 per minute vary widely between videos |
| Frustrations | Auto-captions are "too inaccurate to be used exclusively" on lecture videos | Parton (2016) |
| **Design implication** | Problems sorted by severity; jump straight to each one; fully keyboard-accessible. Wrong words still need a human to spot them, which the jump-to-moment editor speeds up; a glossary check is a later Should-have | US-12 to US-14; NFR-01 |

## Jordan Reid: Digital Accessibility Officer (Reviewer)

| Area | Details | Evidence |
| --- | --- | --- |
| Goal | Make sure the university's published video meets its accessibility duty | WCAG 2.1 AA; the Equality Act 2010 anticipatory duty |
| Context | Reviews captions for many staff and students; cannot watch every video in full | Assumption |
| Constraint | Needs a consistent standard and evidence of who checked what | Assumption |
| Needs | To see whether captions pass the rules before approving them, to send them back with comments, and to keep a record of each decision | Assumption, based on the review workflow in our scope |
| Frustrations | Different staff follow different standards, and there is no record of checks | Assumption |
| **Design implication** | A review workflow with approve and request-changes, plus an audit log of every decision | US-15, US-16 |

---

## Who benefits: the audience

The personas above use CueCheck. The people who benefit are viewers who rely on captions:
- About **18 million** people in the UK have hearing loss, roughly 1 in 3 adults aged 18 to 80 (Akeroyd and colleagues, *International Journal of Audiology*, 2024).
- **61%** of 18 to 24-year-olds have subtitles on even in their own language (YouGov, 2023).

## Sources

- Stagetext (2021) and YouGov (2023), reported at stagetext.org: "YouGov survey supports Stagetext's findings"
- Akeroyd, M. A. and colleagues (2024), *International Journal of Audiology*, reported by Medical Xpress, June 2024
- Parton, B. S. (2016) "Video Captions for Online Courses: Do YouTube's Auto-generated Captions Meet Deaf Students' Needs?", *Journal of Open, Flexible and Distance Learning*, 20(1), pp. 8–18
- Netflix, *Timed Text Style Guide*: General Requirements, and English (USA) guide
- W3C, *WCAG 2.1*, success criterion 1.2.2 Captions (Prerecorded)
- *Equality Act 2010*, anticipatory duty for education providers