# Apple builds for the OpenAIpoc fork

The **Apple builds** workflow builds an Apple silicon Mac app and an arm64 iPhone and iPad device app. Both packages contain the generated tables and require a player-supplied disc image. The standard build produces two ZIPs for later signing. It runs on pushes to `develop` and `khallmark/apple-builds` and on manual dispatch. No Apple credentials are available to the build job.

## Sign a release candidate

In Actions, select **Apple builds → Run workflow**, choose `develop` and enable **Sign both apps and notarize macOS**. Review the commit and the signing scripts before approving the `apple-signing` deployment. The signing job uses a separate hosted Mac. Only the macOS app goes to Apple's notary service.

The job uploads **Apple-signed-encrypted** for seven days. Download and unpack the artifact. Decrypt the files with GnuPG and enter the artifact passphrase at its prompt.

```sh
gpg --output OpenApoc-macOS.zip --decrypt OpenApoc-macOS.zip.gpg
gpg --output OpenApoc-iOS.ipa --decrypt OpenApoc-iOS.ipa.gpg
```

The Mac ZIP includes the stapled ticket. The IPA uses Apple Development provisioning for registered devices. Keep it private because it includes their identifiers. Install through Xcode's Devices and Simulators window with Developer Mode enabled on the device. This workflow does not publish a release or submit to TestFlight.

## Environment setup

Restrict the GitHub environment **apple-signing** to the `develop` branch, require owner review, and store these values as environment secrets. Ordinary pushes and pull requests must never receive them. Export only the two specified identities with their private keys, using the same strong export password. A certificate alone cannot sign.

| Environment secret | Value |
| --- | --- |
| `MACOS_P12_BASE64` | Base64 of the Developer ID Application PKCS#12 export |
| `IOS_P12_BASE64` | Base64 of the Apple Development PKCS#12 export |
| `P12_PASSWORD` | Shared password for the two exports |
| `IOS_PROFILE_BASE64` | Base64 of the matching development profile for `org.openapoc.OpenApoc` or the team's wildcard |
| `APPLE_ID` | Apple Account email for the Developer ID team |
| `APPLE_APP_PASSWORD` | App-specific password for notarization |
| `ARTIFACT_PASSWORD` | Separate high-entropy, single-line passphrase for the two encrypted downloads |

The developer identities must be on the same team. The script derives the team ID from the signed Mac app and checks it against the profile. Renew the profile when the device list changes or the profile expires. To upload a binary value directly from a Mac without printing it, use this pattern with the matching file and secret name.

```sh
base64 -i /path/to/profile.mobileprovision | gh secret set IOS_PROFILE_BASE64 --env apple-signing --repo khallmark/OpenAIpoc
```
