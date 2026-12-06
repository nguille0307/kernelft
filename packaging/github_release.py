"""Maintainer-only publishing tool. Credentials come from Git, never from files."""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from urllib.parse import urlencode

REPO = 'nguille0307/kernelft'
API = f'https://api.github.com/repos/{REPO}'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def credential():
    token = os.environ.get('GITHUB_TOKEN')
    if token:
        return token
    result = subprocess.run(['git', '-c', 'credential.interactive=never', 'credential', 'fill'],
        input=f'protocol=https\nhost=github.com\npath={REPO}.git\n\n', text=True,
        capture_output=True, check=False)
    fields = dict(line.split('=', 1) for line in result.stdout.splitlines() if '=' in line)
    token = fields.get('password')
    if not token:
        raise RuntimeError('No authorized GitHub HTTPS credential is available.')
    return token


def api(path='', *, method='GET', data=None, binary=None):
    url = path if path.startswith('https://uploads.github.com/') else API + path
    body = binary if binary is not None else (json.dumps(data).encode() if data is not None else None)
    request = Request(url, data=body, method=method, headers={
        'Authorization': f'Bearer {credential()}', 'Accept':'application/vnd.github+json',
        'Content-Type':'application/octet-stream' if binary is not None else 'application/json',
        'User-Agent':'KernelFT-release-publisher', 'X-GitHub-Api-Version':'2022-11-28',
    })
    try:
        with urlopen(request, timeout=300) as response:
            return json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f'GitHub request failed (HTTP {exc.code}); credentials are not logged.') from None


def sha256_file(path: Path) -> str:
    """Hash large assets without retaining their contents in memory."""
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def upload_asset(release_id: int, path: Path) -> dict:
    """Stream one already-audited asset to GitHub and return its server metadata."""
    connection = http.client.HTTPSConnection('uploads.github.com', timeout=600)
    try:
        endpoint = f'/repos/{REPO}/releases/{release_id}/assets?' + urlencode({'name': path.name})
        connection.putrequest('POST', endpoint)
        headers = {'Authorization': f'Bearer {credential()}', 'Content-Type': 'application/octet-stream',
                   'Content-Length': str(path.stat().st_size), 'User-Agent': 'KernelFT-release-publisher',
                   'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28'}
        for name, value in headers.items():
            connection.putheader(name, value)
        connection.endheaders()
        with path.open('rb') as stream:
            sent = last_percent = 0
            total = path.stat().st_size
            for block in iter(lambda: stream.read(4 * 1024 * 1024), b''):
                connection.send(block)
                sent += len(block)
                percent = sent * 100 // max(total, 1)
                if percent >= last_percent + 20:
                    print(f'Uploading {path.name}: {percent}%', flush=True)
                    last_percent = percent
        response = connection.getresponse()
        if response.status != 201:
            raise RuntimeError(f'Asset upload failed (HTTP {response.status}); release remains draft.')
        return json.load(response)
    finally:
        connection.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['inspect', 'publish'])
    parser.add_argument('--commit')
    parser.add_argument('--installer', type=Path)
    parser.add_argument('--notes', type=Path)
    args = parser.parse_args()
    repo = api()
    if not repo['private']:
        raise RuntimeError('Publication requires the repository to remain private.')
    if args.action == 'inspect':
        print(json.dumps({'private':repo['private'], 'default_branch':repo['default_branch'],
                          'push':repo.get('permissions', {}).get('push', False)}))
        return
    from kernelft import __version__
    expected = f'KernelFT-{__version__}-windows-x64-setup.exe'
    if not args.commit or not args.installer or args.installer.name != expected or not args.notes:
        raise RuntimeError('A built installer, notes and an exact commit are required.')
    root = Path(__file__).resolve().parents[1]
    assets = [args.installer, *sorted(args.installer.parent.glob(args.installer.stem + '-*.bin')),
              root/'docs'/'ARQUITECTURA-1.5.md', root/'docs'/'REFERENCIA-FUNCIONES-1.5.md']
    if not any(file.suffix == '.bin' for file in assets):
        raise RuntimeError('The full 1.5 installer requires its numbered .bin data files.')
    for file in assets:
        if not file.is_file() or file.is_symlink() or file.stat().st_size >= 2 * 1024**3:
            raise RuntimeError(f'Invalid or oversized release asset: {file.name}')
    hashes = {file.name: sha256_file(file) for file in assets}
    checksum_file = args.installer.parent / f'SHA256SUMS-{__version__}.txt'
    checksum_file.write_text(''.join(f'{digest}  {name}\n' for name, digest in hashes.items()), encoding='ascii')
    assets.append(checksum_file)
    hashes[checksum_file.name] = sha256_file(checksum_file)
    tag = f'v{__version__}'
    existing = [item for item in api('/releases?per_page=100') if item['tag_name'] == tag]
    if existing:
        release = existing[0]
        if not release['draft'] or release['target_commitish'] != args.commit:
            raise RuntimeError('This release already exists for another state; refusing to replace it.')
    else:
        release = api('/releases', method='POST', data={
            'tag_name':tag, 'target_commitish':args.commit,
            'name':f'KernelFT {__version__} — Windows x64', 'draft':True,
            'prerelease':False, 'body':args.notes.read_text(encoding='utf-8'),
        })
    uploaded_assets = {item['name']: item for item in api(f'/releases/{release["id"]}/assets?per_page=100')}
    for file in assets:
        uploaded = uploaded_assets.get(file.name)
        expected_digest = 'sha256:' + hashes[file.name]
        if uploaded and uploaded.get('digest') != expected_digest:
            raise RuntimeError('Existing asset differs; release left as draft for inspection.')
        if not uploaded:
            uploaded = upload_asset(release['id'], file)
        if uploaded.get('digest') != expected_digest:
            raise RuntimeError('GitHub asset digest mismatch; release left as draft.')
    final = api(f'/releases/{release["id"]}', method='PATCH', data={'draft':False})
    print(json.dumps({'url':final['html_url'], 'version':__version__, 'assets':len(assets),
                      'installer_sha256':hashes[args.installer.name]}))


if __name__ == '__main__':
    main()
