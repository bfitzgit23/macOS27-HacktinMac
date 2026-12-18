"""opencore-mbp162: the MacBookPro16,2 laptop's part of an image's OpenCore.

  mbp162.py ESP SOURCE

ESP is the image's EFI partition built by pipeline/stages/build-efi.py (base qemu_reference: the pinned OpenCore
release's binaries, including Drivers). SOURCE is the row mbp162_efi: the laptop EFI built by OpCore-Simplify.

This replaces, in ESP/EFI/OC, the config.plist, ACPI, Kexts and Resources with the laptop EFI's: the OpenCore
binaries and Drivers stay the pinned release's. macos27tool-opencore runs next: it installs the Darwin 27 kernel
repairs, IntelCommpage and M27Exec, keeps the boot-args (and adds -lilubetaall, amfi_get_out_of_my_way=1,
amfi_force_policy=8, auxKCAtBoot=false), and checks every element's reason and every kext's provenance against the
target's platform_data (pipeline/targets/mbp162.json).
"""
import plistlib
import shutil
import sys
import tarfile
import tempfile
from pathlib import Path

KEEP_DRIVERS = True


def source_efi(arg):
    """The EFI folder of SOURCE: a directory holding EFI/OC, or a folder holding OC directly."""
    p = Path(arg)
    if p.is_dir():
        if (p / 'EFI/OC').is_dir():
            return p / 'EFI'
        if (p / 'OC').is_dir():
            return p
        raise SystemExit('opencore-mbp162: %s holds no EFI/OC' % p)
    if p.is_file():
        return None  # a tar: caller extracts it
    raise SystemExit('opencore-mbp162: source EFI %s is missing' % p)


def replace_dir(src, dst):
    if src.is_dir():
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)


def merge(esp, source):
    tmp = None
    p = Path(source)
    if p.is_file():
        tmp = tempfile.TemporaryDirectory(prefix='mbp162-efi-')
        with tarfile.open(p) as tar:
            tar.extractall(tmp.name)
        found = [q.parent for q in Path(tmp.name).rglob('OC/config.plist')]
        if len(found) != 1:
            raise SystemExit('opencore-mbp162: the EFI tar has no unique EFI/OC/config.plist')
        src = found[0].parent
    else:
        src = source_efi(p)
    try:
        oc_src, oc_dst = src / 'OC', esp / 'EFI/OC'
        if not (oc_src / 'config.plist').is_file():
            raise SystemExit('opencore-mbp162: source has no OC/config.plist')
        config = plistlib.loads((oc_src / 'config.plist').read_bytes())
        if not config.get('Kernel', {}).get('Add'):
            raise SystemExit('opencore-mbp162: source config.plist loads no kexts')
        for section in ('ACPI', 'Kexts', 'Resources'):
            replace_dir(oc_src / section, oc_dst / section)
        if (oc_src / 'Tools').is_dir():
            replace_dir(oc_src / 'Tools', oc_dst / 'Tools')
        if not KEEP_DRIVERS:
            replace_dir(oc_src / 'Drivers', oc_dst / 'Drivers')
        shutil.copy2(oc_src / 'config.plist', oc_dst / 'config.plist')
    finally:
        if tmp is not None:
            tmp.cleanup()


def main(argv):
    if len(argv) != 3:
        raise SystemExit('usage: mbp162.py ESP SOURCE_EFI')
    esp, source = Path(argv[1]), Path(argv[2])
    if not (esp / 'EFI/OC').is_dir():
        raise SystemExit('opencore-mbp162: %s/EFI/OC is missing' % esp)
    merge(esp, source)
    config = plistlib.loads((esp / 'EFI/OC/config.plist').read_bytes())
    product = config.get('PlatformInfo', {}).get('Generic', {}).get('SystemProductName')
    print('opencore-mbp162: overlayed the laptop EFI (SMBIOS %s, %d kext entries) onto the base ESP'
          % (product, len(config['Kernel']['Add'])))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
