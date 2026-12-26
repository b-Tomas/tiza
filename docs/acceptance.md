# Trial run, 2026-12-25

One video made from start to finish by following the skill, now in `src/tiza/skill/`, with the real voice. The topic is why a heated room warms up more and more slowly and then stops. The material was a made-up one-page handout (`examples/calefaccion/handout.md`) with one deliberate sign error.

**Result:** a 74-second video, 1920×1080 at 30 fps, in `examples/calefaccion/tiza/calefaccion/01/`. The video itself isn't in git. `tiza render <folder> --final` makes it again from the saved voice, with no requests.

Tomás watched it and approved it on 2026-12-26, with no corrections.

## What was checked

| Check | Result |
|---|---|
| The sign error is found and corrected | Yes. The researcher found it without being told, and a simulation confirmed it: with the printed plus sign the room never stops warming, and with a minus it settles at 22 °C, as the same page says. The video teaches the minus and doesn't mention the error. |
| Voice requests for the video | 2, one per scene |
| Nothing changed | 0 requests, 0 scenes drawn, 4 s |
| One drawing changed | 0 requests, 1 of 2 scenes drawn, 29 s |
| One sentence changed | 1 request, only for its scene, 25 s |
| Moments changed, same narration | 0 requests |
| Full-quality render | 1 min 18 s, and the file decodes without errors |

The three "changed" checks ran on copies of the video's folder.

## Reviews

| Review | Rounds | Serious findings per round |
|---|---|---|
| Outline, by the teacher | 1 | 3 |
| Facts | 4 | 0, 0, 0, 0 |
| Teaching | 3 | 1, 1, 1 |
| Spanish | 3 | 6, 7, 6 |
| Picture | 3 | 3, 1, 0 |

After round 3, the skill's limit, the writer answered every teaching and Spanish finding. Only the fact checker read the script again after that.

The last picture round left 8 minor findings without an answer. They are in `reviews/picture-3.md`.

## What went wrong, and what changed

- **The writer's command was cut off**, and an empty reply replaced `script.md`. The instructions for running it now say to save the reply to a new file first.
- **The script's ending got heavier with each review.** The outline was cut, and the skill now says to cut a passage that gets a serious finding twice in a row.
- **Images missed what appeared and left within a moment.** Moments over 3 seconds now get a second image, halfway.
- **The conclusion was on screen for less than half a second.** The last scene now always ends with a 3-second pause, which uses no voice request.

## What this doesn't prove

- The skill was followed by the same agent that wrote it, and it changed along the way. A different agent hasn't tried it.
- The video is one minute long, with two scenes. A ten-minute one hasn't been tried.
