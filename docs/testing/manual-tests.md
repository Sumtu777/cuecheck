# Manual tests

The automated tests can't check what happens in a real browser: the video, the keyboard and the screen size. These tests were run by hand to cover those gaps.

- **Run by:** Tanvirul Islam Sumtu (lead developer)
- **Date:** [FILL IN: the date you ran them]
- **Browser:** [FILL IN: e.g. Microsoft Edge, with its version number]
- **Code:** `main` with all 118 automated tests passing
- **Accounts:** `maya` (editor) and `sam` (reviewer), created on the test laptop
- **Test media:** Tears of Steel, (CC) Blender Foundation, mango.blender.org, with a caption file containing known problems

## Results

| ID | Test | Steps | Expected | Result |
| --- | --- | --- | --- | --- |
| M1 | Jump to a problem with the mouse | Open a project, click a problem's time | The video moves to that time and the caption shows on it | Pass |
| M2 | Jump to a problem with the keyboard | Press Tab until a problem's time is focused, press Enter | Same as M1, using the keyboard only | Pass |
| M3 | Seek in the video | Drag the video's timeline to another point | The video moves; jumping still works anywhere | Pass |
| M4 | Videos are not public | Open a video's old `/media/...` address | 404 page | Pass |
| M5 | Video needs a login | Log out, then open `/projects/1/video/` | Sent to the login page | Pass |
| M6 | Skip link | Press Tab once on any page, then Enter | "Skip to main content" appears and moves focus to the content | Pass |
| M7 | Narrow screen | Make the window about 400 px wide | The problem list moves under the video; nothing is cut off | Pass |
| M8 | Accessibility score | Lighthouse on the login, My projects and project pages | Accessibility 100 | Pass (100 on all three, 7 December) |
| M9 | Download and re-upload | As `sam`, approve the project; as `maya`, download the captions and upload that file again | Same number of captions; nothing lost | Pass |
| M10 | Edit with a wrong time | Edit a caption so the end is before the start | Error shown; nothing saved | Pass |

## Order used

M1 to M7 and M10 were run while the project was a draft, because a project in review can't be edited. M9 was run after the reviewer approved the project.

## Defects found

None in this run. Defects found earlier by hand (the video showing twice and the jump script saved at the wrong path) were fixed, and each now has an automated regression test.