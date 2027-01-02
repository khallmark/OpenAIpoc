#!/bin/bash
# Only run on a disposable hosted Mac. The signing environment gates this step.
set -euo pipefail
umask 077
[[ ${RUNNER_ENVIRONMENT:-} == github-hosted && ${GITHUB_REPOSITORY:-} == khallmark/OpenAIpoc &&
   ${GITHUB_EVENT_NAME:-} =~ ^(push|workflow_dispatch)$ && ${GITHUB_REF:-} == refs/heads/develop ]] || exit 1
case "$1" in
    macOS)
        kind="Developer ID Application"
        ca=DeveloperIDG2CA.cer
        checksum=f16cd3c54c7f83cea4bf1a3e6a0819c8aaa8e4a1528fd144715f350643d2df3a
        ;;
    iOS)
        kind="Apple Distribution"
        ca=AppleWWDRCAG3.cer
        checksum=dcf21878c77f4198e4b4614f03d696d89c66c66008d4244e1b99161aac91601f
        : "${PROFILE_BASE64:?Missing App Store Connect profile}"
        export -n PROFILE_BASE64
        ;;
    *) exit 1 ;;
esac
for key in IDENTITY_BASE64 P12_PASSWORD APPLE_ID APPLE_APP_PASSWORD; do
    [[ -n ${!key:-} ]] || { echo "Missing environment secret $key" >&2; exit 1; }
    export -n "${key?}"
done
curl -fsS --retry 3 "https://www.apple.com/certificateauthority/$ca" -o "$ca"
echo "$checksum  $ca" | shasum -a 256 -c -

# Keep the certificate imports, temporary keychain and distribution profile in RAM.
disk=$(hdiutil attach -nomount ram://6291456 | awk 'NR == 1 {print $1}')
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
security add-certificates -k "$chain" "$ca"
printf %s "$IDENTITY_BASE64" | base64 -D > "$work/identity.p12"
security import "$work/identity.p12" -k "$chain" -P "$P12_PASSWORD" -T /usr/bin/codesign >/dev/null
security set-key-partition-list -S apple-tool:,apple:,codesign: -s -k "$pass" "$chain" >/dev/null

identity() {
    security find-identity -v -p codesigning "$chain" |
        awk -v kind="\"$1: " 'index($0,kind) {print $2; n++} END {exit n != 1}'
}
cert=$(identity "$kind")
ditto -x -k "$1.zip" "$work/Payload"
app="$work/Payload/OpenApoc.app"
[[ -d $app && ! -L $app && -z $(find "$app" -type l -print -quit) ]]
if [[ $1 == iOS ]]; then
    bundle=com.khallmark.openaipoc
    [[ $(plutil -extract CFBundleIdentifier raw "$app/Info.plist") == "$bundle" ]]
    [[ ! -e "$app/embedded.mobileprovision" ]]
    printf %s "$PROFILE_BASE64" | base64 -D > "$app/embedded.mobileprovision"
    security cms -D -i "$app/embedded.mobileprovision" |
        python3 cmake/apple/ios-entitlements.py "$bundle" "$cert" > "$work/entitlements.plist"
    codesign -f -s "$cert" --generate-entitlement-der --entitlements "$work/entitlements.plist" "$app"
    codesign --verify --strict "$app"
    ipa="$work/OpenAIpoc.ipa"
    ditto -c -k --norsrc --keepParent "$work/Payload" "$ipa"
    export APPLE_APP_PASSWORD
    xcrun altool --validate-app "$ipa" -t ios -u "$APPLE_ID" -p @env:APPLE_APP_PASSWORD
    xcrun altool --upload-app -f "$ipa" -t ios -u "$APPLE_ID" -p @env:APPLE_APP_PASSWORD
    exit 0
fi

[[ $(plutil -extract CFBundleIdentifier raw "$app/Contents/Info.plist") == org.openapoc.OpenApoc ]]
module=("$app"/Contents/Resources/data/mods/live3d/tiles.*)
[[ ${#module[@]} == 1 && -f ${module[0]} ]]
codesign -f -s "$cert" --options runtime --timestamp "${module[0]}"
codesign --verify --strict "${module[0]}"
codesign -f -s "$cert" --options runtime --timestamp "$app"
codesign --verify --strict "$app"
team=$(codesign -dv "$app" 2>&1 | sed -n 's/^TeamIdentifier=//p')
[[ $team =~ ^[A-Z0-9]{10}$ ]]

ditto -c -k --norsrc --keepParent "$app" "$RUNNER_TEMP/submit.zip"
xcrun notarytool submit "$RUNNER_TEMP/submit.zip" --apple-id "$APPLE_ID" --password "$APPLE_APP_PASSWORD" \
    --team-id "$team" --wait --output-format json > "$work/result.json"
[[ $(plutil -extract status raw "$work/result.json") == Accepted ]] || { echo 'Apple did not accept the app'; exit 1; }
xcrun stapler staple "$app"
ditto -c -k --norsrc --keepParent "$app" "$RUNNER_TEMP/OpenApoc-macOS.zip"
ditto -x -k "$RUNNER_TEMP/OpenApoc-macOS.zip" "$RUNNER_TEMP/check-mac"
final="$RUNNER_TEMP/check-mac/OpenApoc.app"
codesign --verify --strict "$final"
xcrun stapler validate "$final"
spctl --assess --type execute "$final"

mv "$RUNNER_TEMP/OpenApoc-macOS.zip" .
