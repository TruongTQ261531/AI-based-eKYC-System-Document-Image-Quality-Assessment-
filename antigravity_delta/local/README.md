# MIDV-2020 private operator check

Use only the authorized checkout that produced the G13 observations. Keep this kit and output outside that checkout. Nothing is uploaded. Use the Python 3.11 x64 environment used for the v12 replay, or install the pinned requirements in a separate environment. In PowerShell from this folder, set the two directories first.

~~~powershell
python -m pip install -r requirements.lock
python -B midv.py "$Root" "$Out" --audit-only
python -B midv.py "$Root" "$Out"
~~~

The first command after installation needs the locked plan.json, roster.json and m20_metadata.json. The join uses type plus zero-padded filename stem across both modalities and requires the original plan and roster SHA-256, all 720 capture links, 1,644 crop links, 1,492 shared crops and 319 shared IDs. The 36 test pairs are indices 05 through 16 inclusive across three passport types. Enrollment and role membership establish physical-ID overlap. They do not establish pixel identity.

The full run writes the overlap first. It also needs the original photo.tar, scan_upright.tar, templates.tar, pinned v5 and Medium recognizers and vocabulary, the 720 observations and the original images. The number-field extension uses a 14% vertical-height margin on the template rectangle and excludes all inspected replacements and all 48 control IDs. Its interval assumes independent physical IDs and does not account for common templates. This measures recognition on author boxes, outside the capture-gate endpoint. Width uses both original pinned models and verified runtime views. Applying capture cutoffs to field confidence is a diagnostic only.

Only return midv_aggregates.json after inspection. No source labels, paths, hash lists or individual rows are needed. Exit code 2 means incomplete. Each invocation rewrites the output, so use different output folders for --expansion-only and --width-only. No training or additional data acquisition occurs.
