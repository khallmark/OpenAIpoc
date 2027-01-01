"""Check a decoded App Store Connect profile and emit only the app's required entitlements."""
import datetime
import hashlib
import plistlib
import sys


def entitlements(profile, bundle, fingerprint):
    allowed = profile["Entitlements"]
    team = profile["TeamIdentifier"][0]
    prefix = profile["ApplicationIdentifierPrefix"][0] + "."
    app_id = prefix + bundle
    if "iOS" not in profile["Platform"] or "ProvisionedDevices" in profile or profile.get("ProvisionsAllDevices"):
        raise ValueError("Device and enterprise profiles cannot go to TestFlight")
    if profile["ExpirationDate"] <= datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None):
        raise ValueError("Expired iOS profile")
    if allowed.get("get-task-allow") or not allowed.get("beta-reports-active"):
        raise ValueError("Expected an App Store distribution profile")
    if allowed["application-identifier"] != app_id or allowed["com.apple.developer.team-identifier"] != team:
        raise ValueError("Profile must match the explicit app identifier and team")
    # Match the certificate fingerprint format printed by security find-identity.
    if not any(hashlib.sha1(c).hexdigest().upper() == fingerprint for c in profile["DeveloperCertificates"]):
        raise ValueError("Profile does not include the Apple Distribution identity")
    return {"application-identifier": app_id, "com.apple.developer.team-identifier": team,
            "get-task-allow": False, "beta-reports-active": True}


if __name__ == "__main__":
    data = plistlib.loads(sys.stdin.buffer.read())
    sys.stdout.buffer.write(plistlib.dumps(entitlements(data, *sys.argv[1:])))
