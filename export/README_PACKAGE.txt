Brightwoven — markdown export bundles (in this folder)
=====================================================

1) README-linked closure (small — recommended for “methodology spine”)
   Files: README_LINK_CLOSURE_MD_PACKAGE_YYYYMMDD.zip
          README_LINK_CLOSURE_MD_MANIFEST.txt

   What it is: Every .md file you can reach by following markdown links starting at
   nanoChat-Brightwoven/README.md only (transitive), plus a few rules:
   - Skips http(s) links; skips .md paths that match transcript-style globs (same as
     .gitignore for training_chat_checkin_* / training_conversation_step_* , etc.).
   - DOC_REVIEW_PACKAGE.md is included if linked, but its outbound links are NOT
     followed (that file is the full doc catalog and would pull in hundreds of files).
   - If the parent workspace README is linked (../README.md), it appears in the zip as
     WORKSPACE_README.md so it does not overwrite repo README.md.

   Extract:
     unzip README_LINK_CLOSURE_MD_PACKAGE_YYYYMMDD.zip -d /path/to/empty/dir

   Or from this folder:
     unzip README_LINK_CLOSURE_MD_PACKAGE_20260330.zip -d ~/brightwoven-md-spine

   Regenerate (writes today’s date in the zip filename):
     cd ..   # nanoChat-Brightwoven
     python scripts/export_readme_link_closure_md.py

2) All git-trackable markdown (large — NOT the README spine)
   File: GITHUB_METHODOLOGY_MD_PACKAGE_*.tar.gz (if present from an older export)
   ~585 files; everything “git add -A” would pick up for *.md. Use only if you really
   want every markdown file in the tree.
