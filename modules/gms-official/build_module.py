#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the gms-official Magisk module ZIP from GMS APKs on your own device.

The three APKs are Google proprietary software and are NOT shipped in this
repo. Pull them from a device that already has official GMS working, then run
this script. It copies the APKs into the module skeleton below and produces a
flashable gms-official.zip.

Usage:
  python3 build_module.py <GmsCore.apk> <Phonesky.apk> <GoogleServicesFramework.apk> [output.zip]

Where to get the APKs (pick one):
  A) From THIS device after official GMS is installed (recommended):
       adb shell su -c 'pm path com.google.android.gms'      # /product/priv-app/GmsCore/GmsCore.apk
       adb shell su -c 'pm path com.android.vending'
       adb shell su -c 'pm path com.google.android.gsf'
       adb shell su -c 'cp <path> /sdcard/'
       adb pull /sdcard/GmsCore.apk .
     (repeat for all three; note: the source may be a split APK under
      /product/priv-app/... — copy the whole APK named above)

  B) From any friend's/old device with the same Android major version.

Expected package mapping (do not mix up):
  GmsCore.apk                  -> com.google.android.gms
  Phonesky.apk                 -> com.android.vending  (Play Store)
  GoogleServicesFramework.apk  -> com.google.android.gsf

Then flash: Magisk -> Modules -> Install from storage -> gms-official.zip -> reboot.
"""
import os, sys, zipfile, hashlib, pathlib

HERE = pathlib.Path(__file__).resolve().parent
TARGETS = {
    'GmsCore.apk': 'com.google.android.gms',
    'Phonesky.apk': 'com.android.vending',
    'GoogleServicesFramework.apk': 'com.google.android.gsf',
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)
    srcs = sys.argv[1:4]
    out = pathlib.Path(sys.argv[4]) if len(sys.argv) > 4 else HERE / 'gms-official.zip'

    staged = HERE / 'system' / 'product' / 'priv-app'
    for apk, pkg in zip(srcs, TARGETS.values()):
        p = pathlib.Path(apk)
        if not p.is_file():
            sys.exit('MISSING: ' + apk)
        # sanity: filename must not be a stub / too small
        if p.stat().st_size < 1_000_000:
            sys.exit('TOO SMALL (likely stub): ' + apk)
        dest_dir = staged / p.stem
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / p.name
        if p.resolve() != dest.resolve():
            import shutil
            shutil.copy2(p, dest)
        print('%-34s %10d bytes  sha256=%s  -> %s' % (
            p.name, p.stat().st_size, sha256(p)[:16], dest.relative_to(HERE)))

    # collect all files from the skeleton, excluding this script and any previous zip
    files = []
    for f in HERE.rglob('*'):
        if f.is_file() and f.suffix not in ('.py', '.zip') and '__pycache__' not in str(f):
            files.append(f)

    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for f in sorted(files):
            z.write(f, f.relative_to(HERE))
    print('\nBUILT: %s  (%d files, %d bytes)' % (out, len(files), out.stat().st_size))
    print('Flash in Magisk: Modules -> Install from storage -> %s -> reboot' % out.name)


if __name__ == '__main__':
    main()
