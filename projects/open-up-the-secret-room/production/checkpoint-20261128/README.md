# Secret Room checkpoint — 2026-11-28

Full review through the first Council request:43 shots,3495frames at24fps (2:25.625). Image222 is selected for a timing trial, not declared anatomically perfect. Next story beat is Council refusal. No new paid footage generated.

Scripts, prompts, authored notes, shotlists, timing snapshots and review annotations are in Git. All stills through222, original alternatives/references, source audio/cached timing and retained original Kling footage are in the accompanying immutable public release. Assembled MP4 previews, WIP, runtime logs and caches are excluded. Other projects' working changes are outside this checkpoint.

Restore, verify and reproduce (use a fresh version if the output exists):

```sh
./.venv/bin/python3 tools/project_media.py restore projects/open-up-the-secret-room/media-manifest.json
./.venv/bin/python3 tools/project_media.py verify projects/open-up-the-secret-room/media-manifest.json
./.venv/bin/python3 projects/open-up-the-secret-room/production/render_story_stills.py --version 14 --shotlist projects/open-up-the-secret-room/production/story-stills-v014/shotlist.json
```

The prepare script is historical and refuses a second application; use the frozen shotlist to render. Public release: https://github.com/ArneGleason/music-visualization-toolkit/releases/tag/secret-room-20261128-council-v001
