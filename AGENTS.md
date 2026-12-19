# Agent instructions

## Keep it simple, and stop when it isn't

Prefer the simple explanation and the simple fix. Investigate with normal tools:
read the code, look at the data the code writes, check git history.

Do not build elaborate diagnostics — decompressing binaries, scanning for UUID
byte patterns, building a reconstructed reference case to validate a guess, and
similar. If a simple check does not settle the question:

1. Stop.
2. Report what you established, what you suspect, and what you could not verify.
3. Ask the user for the one piece of information or test that would
   settle it.

## feature_table.yaml is the source of truth

`feature_table.yaml` lists every asset of the repo with its catalog, tags,
testing and doc state. Tooling reads it and never keeps a parallel list:
`common/asset_list.py` and the asset library are generated from it. When the
table and the code disagree, the table is right and the code is fixed. A name
the table gives more than one row is a bug in the table: report it, do not
merge the rows silently.

## Environment

Run `blender`, not a hardcoded install path such as
`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`. The `blender` on
PATH is the version the project uses; Repport if no such path exists.

Don't ask for which Blender it is all the time. It is 5.3 currently but this is irrelevant. Version issues are not your job.

Every invocation: `bpy.context.preferences.use_preferences_save = False`

## Never touch the user's Blender config
Preferences, startup file, addons, keymaps and themes are personal data.
Never read, list or stat the config folder (`%APPDATA%\Blender Foundation\`,
`~/.config/blender/`, `~/Library/Application Support/Blender/`, anything holding
`userpref.blend` or `startup.blend`) — on any pretext, even to diagnose a bug
the user reports. Never `save_userpref()`, never `save_homefile()`, never install/enable/remove an addon.

