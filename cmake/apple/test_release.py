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
