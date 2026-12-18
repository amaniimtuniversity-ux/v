# UNSEEN REALITY — production archive

Hinglish science documentary series. 1080p30 master, three vertical Shorts,
thumbnail and text kits per episode. Episode 62 is the current release.

## What lives in this repo

| Path | What it is | Size |
|---|---|---|
| `ep62_aryabhata.mp4` | EP62 master, 1080p30, 10:26 | 110.4 MB (Git LFS) |
| `ep62_short1/2/3.mp4` | EP62 Shorts, 1080x1920 | 5.6 / 14.7 / 4.7 MB (LFS) |
| `ep62_thumbnail.jpg` | 1280x720 thumbnail | 176 KB |
| `ep62_youtube_upload_kit.txt` | title, description, tags, chapters | 7 KB |
| `ep62_shorts_reels_kit.txt` | Short titles, captions, posting plan | 5 KB |
| `ep62_fact_check_and_sources.txt` | every spoken claim + sources | 11 KB |
| `EP62_CREDITS_AND_LICENSES.txt` | image + music attribution | 7 KB |
| `ep62_duplicate_check.txt` | overlap check vs earlier episodes | 4 KB |
| `EP62_COMPLETION_RECORD.txt` | delivery record + QC numbers | 7 KB |
| `ep62_production_notes/` | narration script (Hinglish) | 8 KB |
| `ur_studio/` | build system: brand.py, motion.py, build_ep.py, specs | 620 KB |
| `UNSEEN_REALITY_STANDING_UPDATES.txt` | running production log + lessons | 480 lines |

Episode masters are the only large objects. Everything else is text.

## The 100 MB rule

GitHub refuses any single file larger than 100 MB, and a plain push of the
110.4 MB EP62 master will be rejected with:

    remote: error: File ep62_aryabhata.mp4 is 110.41 MB; this exceeds GitHub's
    remote: error: file size limit of 100.00 MB

Three clean ways around it, in order of preference:

1. **Git LFS** (what this repo is configured for) — `git lfs install`, then
   `git lfs track "*.mp4"` is already handled by `.gitattributes`. The free
   LFS quota is 1 GB of storage and 1 GB/month of bandwidth, which covers
   roughly nine episode masters at this size. Watch the bandwidth: cloning the
   repo twice a month burns the quota.
2. **GitHub Releases** — attach the master as a release asset instead of
   committing it. Release assets are allowed up to 2 GB each and do **not**
   count against LFS quota or the repo size. Best route if the repo is public
   and you only need a downloadable backup.
3. **A mirror copy under 100 MB** — `ffmpeg -i ep62_aryabhata.mp4 -c:v libx264
   -crf 31 -preset veryfast -c:a copy ep62_aryabhata_mirror.mp4` produces
   roughly 75 MB. This is a *mirror*, not the master; it is excluded by
   `.gitignore` on purpose so the deliverable is never confused with the
   upload file.

## Do not commit

`.cache/` (image downloads, plates, music, segment renders), `seg_master/`,
`seg_short/` — several hundred MB of regenerable material. All of it is
rebuilt by the scripts in `ur_studio/kit_ep62/`.

## Build an episode

    pip install -q imageio-ffmpeg
    chmod +x ur_studio/bin/*
    cd ur_studio
    MOTION_CRF=29 python3 build_ep.py ep62_spec.json master
    MOTION_CRF=27 python3 build_ep.py ep62_spec.json shorts

Plate pipeline and Commons downloads: `ur_studio/kit_ep62/`
(`wm.py`, `mkplates.py`, `mkspec.py`, `mkthumb.py`).

## Licence

Script and narration: all rights reserved.
Images and music: see `EP62_CREDITS_AND_LICENSES.txt` — mostly CC BY-SA from
Wikimedia Commons plus two CC BY 4.0 tracks by Kevin MacLeod. If you fork this
repo, those credits travel with the media.
