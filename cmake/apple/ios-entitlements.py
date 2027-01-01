"""Check a decoded development profile and emit only the app's required entitlements."""
import datetime
import hashlib
import plistlib
import sys


def entitlements(profile, bundle, fingerprint, team):
    allowed = profile["Entitlements"]
    prefix = profile["ApplicationIdentifierPrefix"][0] + "."
    app_id = prefix + bundle
    if "iOS" not in profile["Platform"] or not profile.get("ProvisionedDevices"):
        raise ValueError("Expected an iOS device profile")
    if profile["ExpirationDate"] <= datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None):
        raise ValueError("Expired iOS profile")
    if not allowed.get("get-task-allow") or allowed["com.apple.developer.team-identifier"] != team:
        raise ValueError("Expected a development profile for the signing team")
    if allowed["application-identifier"] not in (app_id, prefix + "*"):
        raise ValueError("Profile does not cover the app identifier")
    # Match the certificate fingerprint format printed by security find-identity.
    if not any(hashlib.sha1(c).hexdigest().upper() == fingerprint for c in profile["DeveloperCertificates"]):
        raise ValueError("Profile does not include the Apple Development identity")
    return {"application-identifier": app_id, "com.apple.developer.team-identifier": team}


if __name__ == "__main__":
    data = plistlib.loads(sys.stdin.buffer.read())
    sys.stdout.buffer.write(plistlib.dumps(entitlements(data, *sys.argv[1:])))
