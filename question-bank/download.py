"""Download only verified publisher PDF URLs; no third-party packages required."""
import argparse
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--limit', type=int, default=0, help='Maximum PDFs; 0 means all')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    sources = json.loads((ROOT / 'sources.json').read_text(encoding='utf-8'))['sources']
    sources = [s for s in sources if s['format'] == 'pdf']
    if args.limit > 0:
        sources = sources[:args.limit]
    status_path = ROOT / 'download-status.json'
    results = json.loads(status_path.read_text(encoding='utf-8')) if status_path.exists() else {}
    for s in sources:
        destination = ROOT / 'pdfs' / s['level'] / s['subject'] / s['language'] / '-'.join(map(str, s['years'])) / (s['id'] + '.pdf')
        if args.dry_run:
            print(destination.relative_to(ROOT))
            continue
        try:
            if destination.exists():
                payload = destination.read_bytes()
            else:
                request = urllib.request.Request(s['url'], headers={'User-Agent': 'Bondhu-Local-Research/1.0'})
                with urllib.request.urlopen(request, timeout=20) as response:
                    payload = response.read(100 * 1024 * 1024 + 1)
            if not payload.startswith(b'%PDF-') or len(payload) > 100 * 1024 * 1024:
                raise ValueError('Response is not a valid-size PDF; not saved')
            destination.parent.mkdir(parents=True, exist_ok=True)
            if not destination.exists():
                temporary = destination.with_suffix('.part')
                temporary.write_bytes(payload)
                temporary.replace(destination)
            results[s['id']] = {'status': 'downloaded', 'path': destination.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(payload).hexdigest(), 'bytes': len(payload)}
            print('OK', s['id'])
        except Exception as error:
            results[s['id']] = {'status': 'failed', 'error': str(error)}
            print('FAILED', s['id'], str(error))
        pending = status_path.with_suffix('.tmp')
        pending.write_text(json.dumps(results, indent=2), encoding='utf-8')
        pending.replace(status_path)

if __name__ == '__main__':
    main()
