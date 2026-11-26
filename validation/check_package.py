#!/usr/bin/env python3
"""Verify the packaged report identity and local website links; no DAX execution."""
import hashlib
import argparse
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.ids=set()
    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs)
        if 'id' in attrs:
            if attrs['id'] in self.ids: raise AssertionError('Duplicate HTML id: '+attrs['id'])
            self.ids.add(attrs['id'])
        for attr in ('href','src'):
            if attrs.get(attr): self.links.append(attrs[attr])

def main(checksums=False):
    manifest=json.loads((ROOT/'validation/release_manifest.json').read_text())
    pbix=ROOT/manifest['pbix_path']
    actual=hashlib.sha256(pbix.read_bytes()).hexdigest()
    if actual != manifest['pbix_sha256']: raise AssertionError('PBIX checksum mismatch')
    print('PASS | PBIX identity matches supplied release manifest')
    if checksums:
        inventory=json.loads((ROOT/'validation/package_sha256.json').read_text())
        for name,expected in inventory.items():
            path=ROOT/name
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
                raise AssertionError('Release file checksum mismatch: '+name)
        print(f'PASS | Release checksums: {len(inventory)} files (manifest excludes itself)')
    for path in list(ROOT.rglob('*.html')) + list(ROOT.rglob('*.md')):
        parser=Links(); parser.feed(path.read_text(encoding='utf-8'))
        if path.suffix == '.md':
            content=re.sub(r'```.*?```','',path.read_text(encoding='utf-8'),flags=re.S)
            parser.links += re.findall(r'\[[^\]]*\]\(([^\s)]+)\)',content)
        for value in parser.links:
            url=urlsplit(value)
            if url.scheme or url.netloc: continue
            if not url.path:
                if url.fragment and url.fragment not in parser.ids:
                    raise AssertionError(f'Missing anchor {value} in {path}')
            else:
                target=(path.parent/unquote(url.path)).resolve()
                if not target.is_relative_to(ROOT):
                    raise AssertionError(f'Local link escapes repository: {value}')
                if not target.exists():
                    raise AssertionError(f'Missing local target {value} in {path}')
                if target.is_dir(): target=target/'index.html'
                if url.fragment and target.suffix == '.html':
                    other=Links();other.feed(target.read_text(encoding='utf-8'))
                    if unquote(url.fragment) not in other.ids:
                        raise AssertionError(f'Missing target anchor {value} in {path}')
        print('PASS | Local links:',path.relative_to(ROOT))
    for item in ('scripts/prepare_pickup_jl.py','validation/verify_pickup_jl.py','site-config.js','assets/report.js','docs/methodology.md','docs/reproduction.md'):
        if not (ROOT/item).is_file(): raise AssertionError('Missing file: '+item)
    print('PASS | Required project files')
    print('Package checks do not execute Power BI or verify the public embed.')

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checksums',action='store_true',help='Verify delivered file hashes; intentional edits invalidate them')
    main(parser.parse_args().checksums)
