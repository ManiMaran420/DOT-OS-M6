# DOT Store v0.7

The native store retrieves a signed envelope from the repo or imports it through the system picker. The embedded RSA public key authenticates the payload; catalog revision, schema, product, package, URL and APK metadata are checked. The package's exact length, SHA-256, declared package/version/SDK and signing certificate are checked before the regular Android installer confirmation. Unique staging prevents another verified download from silently replacing a prior prompt. No automatic install.

Current catalog revision 2 is development-only. The Android installer can still refuse packages. HTTPS relies on the OS trust store; do not disable certificate checks. If network access fails, use the signed local import. On reset, catalogue floor is cleared with app data. Actual M6 installation, offline selection, reboot and race tests remain pending.
