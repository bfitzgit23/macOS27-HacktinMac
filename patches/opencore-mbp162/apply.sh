#!/bin/sh
# opencore-mbp162 (post, right before macos27tool-opencore; pack mbp162): the MacBookPro16,2 laptop's part of
# OpenCore: overlay the OpenCore EFI built by OpCore-Simplify (row mbp162_efi) onto the pipeline base ESP.
# macos27tool-opencore then adds the Darwin 27 kernel repairs, IntelCommpage, M27Exec and boot-args, and checks
# every element's reason.
set -eu
# The kit's Python for the Mac the assembly runs on (golden-image.py sets OCLP_PYTHON); the builder VM's share copy
# for the legacy runner.
PY=${OCLP_PYTHON:-/private/var/ssdshare/py/bin/python3.12}
"$PY" -I "$P/src/mbp162.py" "$ESP" "$P/inputs/mbp162_efi"
plutil -lint "$ESP/EFI/OC/config.plist"
