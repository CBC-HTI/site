#!/usr/bin/env python3
"""Build the Cloudflare Pages upload zip from site/ (Oct 28). Run from CBC-Website/:
    python3 tools/make_deploy.py v8      -> preview_deploy/cbc-review-v8_upload.zip
site/ now holds _headers, _redirects, robots.txt, sitemap.xml and 404.html itself (tools/seo.py writes them),
so nothing needs copying from preview_deploy/ any more. Work files are left out."""
import os, sys, zipfile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SITE = os.path.join(ROOT, 'site')
LEAVE_OUT_DIRS = {'_v1_rejected', 'ygb-options', 'screenshots'}
LEAVE_OUT_FILES = {'SITEMAP.md', '.DS_Store'}
tag = sys.argv[1] if len(sys.argv) > 1 else 'latest'
out = os.path.join(ROOT, 'preview_deploy', f'cbc-review-{tag}_upload.zip')
n = 0
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for d, dirs, files in os.walk(SITE):
        rel = os.path.relpath(d, SITE)
        dirs[:] = [x for x in dirs if not (rel == '.' and x in LEAVE_OUT_DIRS) and not x.startswith('.')]
        for f in files:
            if f in LEAVE_OUT_FILES or f.startswith('.'):
                continue
            # unused images that are on disk but not referenced stay out too
            if rel == 'img' and f.startswith(('bien-etre-jungle', 'band-active')):
                continue
            z.write(os.path.join(d, f), os.path.normpath(os.path.join(rel, f)))
            n += 1
print(f'{out}: {n} files')
