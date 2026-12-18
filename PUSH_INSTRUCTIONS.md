HOW TO GET THIS ONTO GITHUB — three routes, pick one
====================================================

STATE OF PLAY (checked 2026-11-24)
----------------------------------
- github.com IS reachable from this sandbox (api.github.com -> HTTP 200,
  git ls-remote works). So a push is technically possible from here.
- It still needs YOUR credentials. Do not paste a personal access token
  into the chat or into a workspace file: credential paths are stripped
  from workspace snapshots anyway, so it would have to be re-entered every
  session, and a leaked token can rewrite your repos.
- Recommended: you run the four commands below on your own machine. The
  scaffold in this folder (.gitattributes, .gitignore, README.md) is
  already written to keep the big files out of normal git history.

WHY THE VIDEO "ISN'T SHOWING UP" IN THE WORKSPACE
-------------------------------------------------
Two separate limits, not one:

1. PREVIEW — a 110 MB MP4 will not play in the in-app viewer. The viewer is
   fine with the format, but a file that size has to be fully fetched before
   it plays, and the sandbox preview gives up long before that. The file is
   intact: ffprobe reads 626.30 s out of it, and the QC frames came out of
   this exact file.
2. SNAPSHOT BUDGET — this workspace is 168 MB (135 MB of it EP62 media).
   The saved snapshot is capped around 128 MB, so a save can drop the
   largest files. That is why EP62 keeps "not appearing": it is the first
   thing over the line. Nothing is corrupted; it simply does not fit.

Rule to remember: the workspace is a workbench, not an archive. YouTube (and
now GitHub) is the archive.


ROUTE A — RELEASE ASSET (easiest, no LFS quota, 2 GB per file)
--------------------------------------------------------------
1. Create the repo on github.com (private is fine), do NOT initialise with a
   README.
2. On your machine, in the folder that holds the EP62 files:

       git init
       git add .gitignore .gitattributes README.md
       git add *.txt ep62_thumbnail.jpg ur_studio/*.py ur_studio/*.json
       git commit -m "EP62: kits, thumbnail, specs, build system"
       git branch -M main
       git remote add origin git@github.com:<you>/unseen-reality.git
       git push -u origin main

   (the .gitignore already excludes *.mp4 mirrors and .cache/)
3. Upload the videos as RELEASE assets, not as commits:
   - github.com/<you>/unseen-reality/releases/new
   - tag: ep62, title: "EP62 — Aryabhata & the Ancient Indian Star Watchers"
   - drag ep62_aryabhata.mp4, ep62_short1/2/3.mp4 into "Attach binaries"
   - publish

   Each asset gets a stable download URL you can paste into the YouTube
   description or keep as your backup copy.


ROUTE B — GIT LFS (keeps everything in one clone)
-------------------------------------------------
    git lfs install
    git lfs track "*.mp4"          # .gitattributes already does this
    git add .gitattributes
    git add ep62_aryabhata.mp4 ep62_short*.mp4
    git commit -m "EP62 master + shorts (LFS)"
    git push

Quota: free LFS = 1 GB storage + 1 GB/month bandwidth. One episode set is
~135 MB, so about 7 episodes fit in storage — but every fresh clone of the
repo downloads them again. For a growing archive, Route A scales better.


ROUTE C — SMALL REPO, VIDEO STAYS ON YOUTUBE
--------------------------------------------
Commit only the text, thumbnails, specs and scripts (~33 MB, no LFS needed
at all) and treat the uploaded YouTube file as the master. Add one line to
the README per episode: episode URL + the fact-check file. This is the
cheapest long-term shape if you never need to re-download a master.


WHAT *NOT* TO DO
----------------
- Do not `git add .` from /home/user. It would sweep in .cache/, every old
  thumbnail and possibly a credential file. Add paths explicitly.
- Do not commit a re-encoded "master". If you need a smaller copy for git,
  name it *_mirror.mp4 and keep the real master out of the repo.
- Do not force-push a repo that already carries LFS objects; rewrite LFS
  history only with `git lfs migrate`, never by deleting .git.
- Do not put the personal access token in a file in this workspace. Use
  `gh auth login` or an SSH key on your own machine.


MAINTENANCE NOTE FOR THIS WORKSPACE
-----------------------------------
Until the EP62 media is moved out, every turn-end save is running against a
168 MB workspace with a ~128 MB budget. If you want the workspace to stay
reliable, either:
  (a) upload the videos to YouTube/GitHub, then tell me to delete the
      ep62_*.mp4 files (kits, thumbnail, tests and notes all survive), or
  (b) keep only a 720p review copy here and hold the master elsewhere.
Option (a) leaves a ~34 MB workspace that will never hit the limit.
