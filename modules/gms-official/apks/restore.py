#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rebuild the three official GMS APKs from the 5 MB split parts.

Reads manifest.json + gms-apks.partNN from this directory, verifies every
part's SHA-256, concatenates them, splits back into the three APKs using the
sizes in manifest.json, and verifies each APK's SHA-256.

Usage:
    python3 restore.py            # rebuild into ./rebuilt/
    python3 restore.py /path/out  # custom output dir

Then feed the rebuilt APKs to ../build_module.py to make the flashable zip.
Only Python standard library is used.
"""
import hashlib, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    dest = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'rebuilt'
    m = json.loads((HERE / 'manifest.json').read_text(encoding='utf-8'))

    # 1. verify + concatenate all parts in manifest order
    buf = bytearray()
    for p in m['parts']:
        data = (HERE / p['name']).read_bytes()
        if len(data) != p['bytes'] or sha(data) != p['sha256']:
            sys.exit('CHECKSUM MISMATCH: %s (re-download this part)' % p['name'])
        buf.extend(data)
        print('  ok  %s (%d bytes)' % (p['name'], len(data)))

    if len(buf) != m['combined_bytes'] or sha(bytes(buf)) != m['combined_sha256']:
        sys.exit('COMBINED CHECKSUM MISMATCH (parts are incomplete or out of order)')

    # 2. split back into the individual APKs by declared sizes
    dest.mkdir(parents=True, exist_ok=True)
    off = 0
    for a in m['apks']:
        data = bytes(buf[off:off + a['bytes']])
        if len(data) != a['bytes'] or sha(data) != a['sha256']:
            sys.exit('APK CHECKSUM MISMATCH: %s' % a['name'])
        (dest / a['name']).write_bytes(data)
        print('  rebuilt  %s (%d bytes)' % (a['name'], len(data)))
        off += a['bytes']

    print('\nOK  %d APKs rebuilt -> %s' % (len(m['apks']), dest))
    print('Next: python3 ../build_module.py %s' %
          ' '.join(str(dest / a['name']) for a in m['apks']))


if __name__ == '__main__':
    main()
