#!/bin/bash
# Only run on a disposable hosted Mac. The signing environment gates this step.
set -euo pipefail
umask 077
[[ ${RUNNER_ENVIRONMENT:-} == github-hosted && ${GITHUB_REPOSITORY:-} == khallmark/OpenAIpoc &&
   ${GITHUB_EVENT_NAME:-} == workflow_dispatch && ${GITHUB_REF:-} == refs/heads/develop ]] || exit 1
for key in MACOS_P12_BASE64 IOS_P12_BASE64 IOS_PROFILE_BASE64 P12_PASSWORD APPLE_ID APPLE_APP_PASSWORD ARTIFACT_PASSWORD; do
    [[ -n ${!key:-} ]] || { echo "Missing environment secret $key" >&2; exit 1; }
    export -n "${key?}"
done

# Keep the certificate imports, temporary keychain and embedded device profile in RAM.
disk=$(hdiutil attach -nomount ram://2097152 | awk 'NR == 1 {print $1}')
[[ $disk =~ ^/dev/disk[0-9]+$ ]] || exit 1
volume="OpenApoc-$GITHUB_RUN_ID"
work="/Volumes/$volume"
chain="$work/signing.keychain-db"
cleanup() {
    security delete-keychain "$chain" >/dev/null 2>&1 || true
    hdiutil detach "$disk" -force
}
trap cleanup EXIT
diskutil eraseVolume HFS+ "$volume" "$disk" >/dev/null
test -w "$work"
pass=$(openssl rand -hex 32)
security create-keychain -p "$pass" "$chain"
security set-keychain-settings -lut 7200 "$chain"
security unlock-keychain -p "$pass" "$chain"
security list-keychains -d user -s "$chain" "$HOME/Library/Keychains/login.keychain-db"
security add-certificates -k "$chain" DeveloperIDG2CA.cer AppleWWDRCAG3.cer
for key in MACOS_P12_BASE64 IOS_P12_BASE64; do
    printf %s "${!key}" | base64 -D > "$work/identity.p12"
    security import "$work/identity.p12" -k "$chain" -P "$P12_PASSWORD" -T /usr/bin/codesign >/dev/null
done
security set-key-partition-list -S apple-tool:,apple:,codesign: -s -k "$pass" "$chain" >/dev/null

identity() {
    security find-identity -v -p codesigning "$chain" |
        awk -v kind="\"$1: " 'index($0,kind) {print $2; n++} END {exit n != 1}'
}
mac_id=$(identity 'Developer ID Application')
ios_id=$(identity 'Apple Development')
mac="$work/mac/OpenApoc.app"
ios="$work/Payload/OpenApoc.app"
ditto -x -k macOS.zip "$work/mac"
ditto -x -k iOS.zip "$work/Payload"
# Only the two expected standalone app bundles may receive a signature.
[[ $(plutil -extract CFBundleIdentifier raw "$mac/Contents/Info.plist") == org.openapoc.OpenApoc ]]
[[ $(plutil -extract CFBundleIdentifier raw "$ios/Info.plist") == org.openapoc.OpenApoc ]]
[[ ! -e "$ios/embedded.mobileprovision" ]]
[[ -z $(find "$mac" "$ios" -type l -print -quit) ]]
codesign -f -s "$mac_id" --options runtime --timestamp "$mac"
codesign --verify --strict "$mac"
team=$(codesign -dv "$mac" 2>&1 | sed -n 's/^TeamIdentifier=//p')
[[ $team =~ ^[A-Z0-9]{10}$ ]]

printf %s "$IOS_PROFILE_BASE64" | base64 -D > "$ios/embedded.mobileprovision"
security cms -D -i "$ios/embedded.mobileprovision" |
    python3 cmake/apple/ios-entitlements.py org.openapoc.OpenApoc "$ios_id" "$team" > "$work/entitlements.plist"
codesign -f -s "$ios_id" --generate-entitlement-der --entitlements "$work/entitlements.plist" "$ios"
codesign --verify --strict "$ios"
ditto -c -k --norsrc --keepParent "$work/Payload" "$work/OpenApoc-iOS.ipa"
ditto -x -k "$work/OpenApoc-iOS.ipa" "$work/check-ios"
codesign --verify --strict "$work/check-ios/Payload/OpenApoc.app"

ditto -c -k --norsrc --keepParent "$mac" "$work/submit.zip"
xcrun notarytool submit "$work/submit.zip" --apple-id "$APPLE_ID" --password "$APPLE_APP_PASSWORD" \
    --team-id "$team" --wait --output-format json > "$work/result.json"
[[ $(plutil -extract status raw "$work/result.json") == Accepted ]] || { echo 'Apple did not accept the app'; exit 1; }
xcrun stapler staple "$mac"
ditto -c -k --norsrc --keepParent "$mac" "$work/OpenApoc-macOS.zip"
ditto -x -k "$work/OpenApoc-macOS.zip" "$work/check-mac"
final="$work/check-mac/OpenApoc.app"
codesign --verify --strict "$final"
xcrun stapler validate "$final"
spctl --assess --type execute "$final"

# An IPA contains registered device IDs. Only ciphertext may leave this runner.
for file in OpenApoc-macOS.zip OpenApoc-iOS.ipa; do
    printf '%s\n' "$ARTIFACT_PASSWORD" | gpg --no-symkey-cache --batch --pinentry-mode loopback --passphrase-fd 0 \
        --symmetric --cipher-algo AES256 --output "$file.gpg" "$work/$file"
done
