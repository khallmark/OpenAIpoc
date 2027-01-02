"""Release metadata and TestFlight boundaries. No developer credentials required."""
import datetime
import hashlib
from pathlib import Path
import plistlib
import runpy
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
entitlements = runpy.run_path(str(ROOT / "ios-entitlements.py"))["entitlements"]
BUNDLE = "com.khallmark.openaipoc"
CERT = hashlib.sha1(b"certificate").hexdigest().upper()


class AppleRelease(unittest.TestCase):
    def setUp(self):
        self.profile = {
            "TeamIdentifier": ["TEAM"],
            "ApplicationIdentifierPrefix": ["PREFIX"],
            "Entitlements": {"application-identifier": "PREFIX." + BUNDLE,
                             "com.apple.developer.team-identifier": "TEAM",
                             "beta-reports-active": True},
            "ExpirationDate": datetime.datetime(2099, 1, 1),
            "Platform": ["iOS"],
            "DeveloperCertificates": [b"certificate"],
        }

    def test_battle_progress(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "progress"
            subprocess.run(["c++", "-std=c++17", "-I", ROOT.parents[1],
                            ROOT / "test_progress.cpp", "-o", exe], check=True)
            subprocess.run([exe], check=True)

    @unittest.skipUnless(sys.platform == "darwin", "uses Apple CommonCrypto")
    def test_city_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = ROOT.parents[1]
            exe = Path(tmp) / "city-cache"
            subprocess.run(["clang++", "-std=c++17", "-I", root, "-I", root / "dependencies/glm",
                            "-I", root / "dependencies/fmt/include", ROOT / "test_city_cache.cpp", "-o", exe], check=True)
            subprocess.run([exe, Path(tmp) / "patches.bin"], check=True)

    @unittest.skipUnless(sys.platform == "darwin", "uses Apple nm")
    def test_live3d_bundles(self):
        with tempfile.TemporaryDirectory() as tmp:
            build = Path(tmp)
            mod = build / "mods/live3d"
            (mod / "battle").mkdir(parents=True)
            (mod / "baker/models").mkdir(parents=True)
            public = {"baker/models/example.glb", "baker/battle.js", "baker/pictures.json",
                      "baker/patches.json", "baker/stamps.txt", "modinfo.xml", "city-alien.bin", "toronto.bin", "models.dat",
                      "battle/models.dat", "battle/debris.dat"}
            for name in public | {"battle/01.bin", "battle/props.dat", "cd.iso"}:
                (mod / name).write_bytes(b"test")
            symbols = ["metal_frame_v1", "tile_renderer_v5", "battle_renderer_v4",
                       "model_preview_v1", "tile_fire_v1"]
            code = "".join("void openapoc_" + name + "(void) {}" for name in symbols)
            subprocess.run(["clang", "-x", "c", "-bundle", "-", "-o", mod / "tiles.so"],
                           input=code, text=True, check=True)
            for platform in ("macOS", "iOS"):
                app = build / (platform + ".app")
                home = app if platform == "iOS" else app / "Contents/Resources"
                dest = home / "data/mods/live3d"
                dest.parent.mkdir(parents=True)
                if platform == "iOS":
                    (app / "OpenApoc").write_bytes((mod / "tiles.so").read_bytes())
                cmd = ["bash", ROOT / "live3d.sh", platform, build, app, mod]
                subprocess.run(cmd, check=True)
                files = {str(f.relative_to(dest)) for f in dest.rglob("*") if f.is_file()}
                self.assertEqual(files, public if platform == "iOS" else public | {"tiles.so"})
                self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)

    def test_ios_bluetooth_purpose(self):
        info = plistlib.loads((ROOT.parent / "ios/Info.plist.in").read_bytes())
        self.assertIn("controller", info.get("NSBluetoothAlwaysUsageDescription", "").lower())

    def test_ios_export_compliance(self):
        info = plistlib.loads((ROOT.parent / "ios/Info.plist.in").read_bytes())
        self.assertIs(info.get("ITSAppUsesNonExemptEncryption"), False)

    def test_landscape_ipad_requires_full_screen(self):
        info = plistlib.loads((ROOT.parent / "ios/Info.plist.in").read_bytes())
        orientations = info["UISupportedInterfaceOrientations~ipad"]
        if len(orientations) < 4:
            self.assertTrue(info.get("UIRequiresFullScreen"))

    def test_distribution(self):
        signed = entitlements(self.profile, BUNDLE, CERT)
        self.assertTrue(signed["beta-reports-active"])
        self.assertFalse(signed["get-task-allow"])
        self.assertEqual(signed["application-identifier"], "PREFIX." + BUNDLE)

    def test_wrong_profiles(self):
        changes = [{"ProvisionedDevices": ["phone"]}, {"ProvisionedDevices": []},
                   {"ProvisionsAllDevices": True}, {"DeveloperCertificates": []},
                   {"ExpirationDate": datetime.datetime(2000, 1, 1)}, {"Platform": ["macOS"]}]
        for key, value in [("get-task-allow", True), ("beta-reports-active", False),
                           ("application-identifier", "PREFIX.*"), ("com.apple.developer.team-identifier", "OTHER")]:
            changes.append({"Entitlements": {**self.profile["Entitlements"], key: value}})
        for change in changes:
            with self.subTest(change=change), self.assertRaises(ValueError):
                entitlements({**self.profile, **change}, BUNDLE, CERT)

    @unittest.skipUnless(sys.platform == "darwin", "uses macOS plutil")
    def test_matching_builds(self):
        with tempfile.TemporaryDirectory() as folder:
            for platform in ("ios", "macos"):
                dst = Path(folder) / "Info.plist"
                dst.write_bytes((ROOT.parent / platform / "Info.plist.in").read_bytes())
                for utc, expected in [("2027-01-01T00:01:02Z", "20270101.0001.02"),
                                      ("2027-12-31T23:59:59Z", "20271231.2359.59")]:
                    subprocess.run(["bash", ROOT / "stamp.sh", utc, dst], check=True)
                    plist = plistlib.loads(dst.read_bytes())
                    self.assertEqual(plist["CFBundleVersion"], expected)
                    self.assertEqual(plist["OpenAIpocBuildUTC"], utc)


if __name__ == "__main__":
    unittest.main()
