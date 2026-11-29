"""Check cited public URL availability; this does not verify source semantics."""
import concurrent.futures
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')


def check(url):
    try:
        request = urllib.request.Request(url, headers={'User-Agent': 'AutoLab-Reference-Check/1.1', 'Range': 'bytes=0-511'})
        with urllib.request.urlopen(request, timeout=12) as response:
            response.read(512)
            return {'url': url, 'status': response.status, 'resolvedUrl': response.url}
    except urllib.error.HTTPError as exc:
        return {'url': url, 'status': exc.code, 'error': str(exc)}
    except Exception as exc:
        return {'url': url, 'status': None, 'error': str(exc)}


def main():
    # Limit this release audit to references actually used by the new batch.
    citations = {}
    payload=json.loads((ROOT/'question_bank.json').read_text(encoding='utf-8-sig'))
    for q in payload['questions']:
        for reference in q.get('references', []):
            url=reference if isinstance(reference,str) else reference['url']
            citations.setdefault(url, []).append(q['id'])
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        results = list(pool.map(check, sorted(citations)))
    for result in results:
        result['questions'] = citations[result['url']]
    review_file = ROOT/'reports'/'reference-web-review-v1.1.json'
    web_confirmed = set(json.loads(review_file.read_text(encoding='utf-8')).get('confirmedUrls', [])) if review_file.exists() else set()
    for result in results:
        result['webToolReadConfirmed'] = result['url'] in web_confirmed
    failures = [r for r in results if (r['status'] is None or r['status'] >= 400) and not r['webToolReadConfirmed']]
    report = {'scope': 'Authoritative active question_bank.json', 'uniqueUrls': len(results), 'reachable': len(results)-len(failures), 'results': results, 'note': 'HTTP reachability is not a semantic or standards certification. webToolReadConfirmed records separately documented official-page reads when the local Python client could not validate the certificate chain. TLS verification remains enabled.'}
    (ROOT/'reports'/'reference-links-v1.1.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'uniqueUrls':len(results),'reachable':len(results)-len(failures),'needsInspection':failures},ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
