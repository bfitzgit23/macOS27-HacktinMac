# opencore-mbp162

The laptop's part of the image's OpenCore (pack `mbp162`): the OpenCore EFI the owner built with
OpCore-Simplify for a 13th Gen Intel Core i7-13620H laptop, with its SMBIOS forced to the M4 MacBook Pro 14-inch
identifier `Mac16,1` (Apple Silicon; board `J604AP`; WhateverXe, VoodooI2C and VoodooPS2, battery and light sensor,
BrightnessKeys, Intel Wi-Fi/Bluetooth, AppleALC, Realtek Ethernet). **The forced Mac16,1 identity is not valid for
x86_64:** OpenCore 1.0.8 has no Mac16,1 platform data, and macOS x86_64 does not support an Apple Silicon model.

## How it works

`apply.sh` runs `src/mbp162.py` on the EFI partition that `pipeline/stages/build-efi.py` made for the mbp162 target
(base `qemu_reference`: the pinned OpenCore release binaries and Drivers), right before
[macos27tool-opencore](../macos27tool-opencore/README.md). From the harvested directory row `mbp162_efi` (the laptop
EFI, kept in the store, never committed) it takes:

| Part | What is taken |
|---|---|
| `config.plist` | The laptop's full OpenCore configuration: SMBIOS Mac16,1 (forced M4 MacBook Pro 14-inch identifier) with a new identity, quirks, ACPI adds/patches, DeviceProperties, enabled kext list, NVRAM (boot-args, csr-active-config, RestrictEvents `revpatch`, Bluetooth keys), picker and security settings. |
| `Kexts/` | All kexts the config loads: Lilu, VirtualSMC and its SMC plug-ins (battery, light sensor, processor, SuperIO), WhateverXe, VoodooI2C/VoodooGPIO/VoodooI2CHID, VoodooPS2Controller and plug-ins, BrightnessKeys, CpuTopologyRebuild, AMFIPass, AppleALC, SimpleHDA, RealtekRTL8111, IntelBluetoothFirmware, BlueToolFixup, BTLEAdvFixup, ForbiddenItlwm, NVMeFix, RestrictEvents, USBToolBox and UTBDefault, XHCI-unsupported. |
| `ACPI/` | The laptop's SSDTs: ALS0, Disable_NVMe_PEG2, EC, GPI0, MCHC, PLUG-ALT, PNLF, RTCAWAC, SBUS, USB-Reset, USBX, XOSI. |
| `Resources/` | The OpenCanopy icons and labels (the GoldenGate theme). |
| `Drivers/` and OpenCore binaries | **Not** taken: they stay the pipeline's pinned OpenCore release. |

`macos27tool-opencore` then installs the Darwin 27 kernel repairs, IntelCommpage and M27Exec, keeps the laptop's
boot-args and adds its own switches, and checks every element's reason and every kext's provenance against the mbp162
target's `platform_data` (`opencore_reasons`, `kext_provenance`). The harvested kexts are kept byte-for-byte from the
laptop EFI; a release cut does not ship them.

## Verify

- `python3.14 -I -B -m unittest discover -s patches/opencore-mbp162/tests`.
- `python3.14 -I pipeline/patches.py plan pipeline/profiles/mbp162.json pipeline/targets/mbp162.json 26B131/25G342`.
- Build log: `opencore-mbp162: overlayed the laptop EFI (SMBIOS Mac16,1, N kext entries) onto the base ESP`.
- On the laptop: `sysctl hw.model` is Mac16,1; the trackpad, keyboard, battery, brightness keys and Wi-Fi work.

## Validation

NEEDS VALIDATION: host tests only; no mbp162 image is built or booted yet.

## Revisions
- r2 2026-12-18 SMBIOS forced to the M4 MacBook Pro 14-inch identifier Mac16,1 (Apple Silicon, board J604AP), with a new serial, MLB, UUID and ROM. This identity is unvalidated and not valid for x86_64.
- r1 2026-12-18 New: MacBookPro16,2 laptop model pack from the owner's OpCore-Simplify EFI (row `mbp162_efi`): overlays its config.plist, ACPI, Kexts and Resources onto the pipeline base ESP; target, profile, set and assembly added.
