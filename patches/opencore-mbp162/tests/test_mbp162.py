"""src/mbp162.py on a fixture ESP and source EFI tree."""
from pathlib import Path
import plistlib
import runpy
import shutil
import tempfile
import unittest

PATCH = Path(__file__).resolve().parents[1]
TOP = PATCH.parents[1]
M = runpy.run_path(str(PATCH / 'src/mbp162.py'))


def tree(root, kext, driver=b'driver'):
    (root / 'OC/Kexts' / kext / 'Contents/MacOS').mkdir(parents=True)
    (root / 'OC/Kexts' / kext / 'Contents/MacOS' / kext[:-5]).write_bytes(b'x')
    (root / 'OC/ACPI').mkdir(parents=True)
    (root / 'OC/ACPI/SSDT-TEST.aml').write_bytes(b'aml')
    (root / 'OC/Resources/Image').mkdir(parents=True)
    (root / 'OC/Resources/Image/test.icns').write_bytes(b'icns')
    (root / 'OC/config.plist').write_bytes(plistlib.dumps({
        'PlatformInfo': {'Generic': {'SystemProductName': 'MacBookPro16,2'}},
        'Kernel': {'Add': [{'BundlePath': kext, 'Enabled': True}]}}))
    (root / 'OC/Drivers').mkdir(parents=True)
    (root / 'OC/Drivers/OpenRuntime.efi').write_bytes(driver)


class Mbp162(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, self.d)
        tree(self.d / 'src/EFI', 'New.kext')
        tree(self.d / 'esp/EFI', 'Old.kext', driver=b'release-driver')
        (self.d / 'esp/EFI/OC/Kexts/Old.kext/old').write_bytes(b'old')

    def run_it(self):
        M['main'](['mbp162.py', str(self.d / 'esp'), str(self.d / 'src')])
        return plistlib.loads((self.d / 'esp/EFI/OC/config.plist').read_bytes())

    def test_overlays_config_kexts_acpi_resources(self):
        c = self.run_it()
        self.assertEqual(c['PlatformInfo']['Generic']['SystemProductName'], 'MacBookPro16,2')
        self.assertTrue((self.d / 'esp/EFI/OC/Kexts/New.kext/Contents/MacOS/New').is_file())
        self.assertFalse((self.d / 'esp/EFI/OC/Kexts/Old.kext').exists())
        self.assertTrue((self.d / 'esp/EFI/OC/ACPI/SSDT-TEST.aml').is_file())
        self.assertTrue((self.d / 'esp/EFI/OC/Resources/Image/test.icns').is_file())

    def test_keeps_the_pipeline_drivers(self):
        self.run_it()
        self.assertEqual((self.d / 'esp/EFI/OC/Drivers/OpenRuntime.efi').read_bytes(), b'release-driver')

    def test_refuses_a_source_without_config(self):
        (self.d / 'src/EFI/OC/config.plist').write_bytes(b'not a plist')
        with self.assertRaises(Exception):
            self.run_it()

    def test_apply_runs_before_m27_opencore(self):
        order = [l.split('#')[0].strip() for l in (TOP / 'pipeline/order.txt').read_text().splitlines()]
        self.assertLess(order.index('opencore-mbp162'), order.index('macos27tool-opencore'))

    @unittest.skipUnless((TOP / 'store/inputs/mbp162-efi/OC/config.plist').is_file(), 'needs row mbp162_efi')
    def test_the_real_laptop_efi_row_overlays(self):
        M['main'](['mbp162.py', str(self.d / 'esp'), str(TOP / 'store/inputs/mbp162-efi')])
        c = plistlib.loads((self.d / 'esp/EFI/OC/config.plist').read_bytes())
        self.assertEqual(c['PlatformInfo']['Generic']['SystemProductName'], 'MacBookPro16,2')
        self.assertTrue((self.d / 'esp/EFI/OC/Kexts/VoodooI2C.kext').is_dir())
        self.assertTrue((self.d / 'esp/EFI/OC/ACPI/SSDT-PNLF.aml').is_file())
        self.assertEqual((self.d / 'esp/EFI/OC/Drivers/OpenRuntime.efi').read_bytes(), b'release-driver')


if __name__ == '__main__':
    unittest.main()
