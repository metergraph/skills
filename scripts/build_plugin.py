"""Build/check the source-only directory submission from canonical skill files."""
import argparse
import json
import os
import struct
from pathlib import Path
import stat

from package import collect

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / 'plugin'


def snapshot(directory, prefix):
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        return dict(collect(fd, prefix))
    finally:
        os.close(fd)


def expected_files():
    # Only the directory distribution is limited to hosted workflows.
    meta = snapshot(ROOT / '.claude-plugin', '.claude-plugin')
    manifest = json.loads(meta['.claude-plugin/plugin.json'])
    manifest.update(version='0.9.4', description=(
        'Draft evals, investigate LLM costs and errors, and compare experiments '
        'using read-only Metergraph metadata.'))
    files = {
        '.claude-plugin/plugin.json': (json.dumps(manifest, indent=2) + '\n').encode(),
        '.claude-plugin/icon.png': meta['.claude-plugin/icon.png'],
    }
    local = snapshot(ROOT / 'claude', 'claude')
    workflows = {
        'setup': local['claude/setup.md'],
        'feature': local['claude/feature.md'],
        'investigate': snapshot(ROOT / 'codex' / 'templates', 'templates')['templates/investigate.md'],
        'evidence': snapshot(ROOT / 'skills', 'skills')['skills/metergraph-evidence/SKILL.md'],
    }
    for name, data in workflows.items():
        path = f'skills/metergraph-{name}/SKILL.md'
        files[path] = data.rstrip() + b'\n\n' + local['claude/boundary.md']
    # The directory discovers this default filename without a manifest icon field.
    icon = files['.claude-plugin/icon.png']
    if icon[:8] != b'\x89PNG\r\n\x1a\n' or len(icon) >= 2 * 1024 * 1024:
        raise ValueError('Icon must be a PNG under 2 MB')
    width, height = struct.unpack('>II', icon[16:24])
    if width != height or not 512 <= width <= 2048:
        raise ValueError('Icon must be square, 512–2048 pixels')
    # Claude discovers OAuth from the HTTP challenge. Allow no embedded credentials,
    # launch commands, extra servers or host-specific authentication extensions.
    path = ROOT / '.mcp.json'
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as source:
        if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
            raise ValueError('Expected a regular MCP configuration file')
        config = source.read()
    server = {'type': 'http', 'url': 'https://app.metergraph.dev/v1/agent/mcp'}
    if json.loads(config) != {'mcpServers': {'metergraph': server}}:
        raise ValueError('Expected only the hosted Metergraph HTTP server')
    files['.mcp.json'] = config
    files['LICENSE.txt'] = (ROOT / 'LICENSE').read_bytes()
    files['README.md'] = (ROOT / 'PLUGIN_README.md').read_bytes()
    for name, content in files.items():
        if Path(name).suffix not in {'.md', '.txt', '.json', '.png'}:
            raise ValueError(f'Unsupported submission file: {name}')
        if not name.endswith('.png'):
            content.decode('utf-8')
            if b'\0' in content:
                raise ValueError(f'NUL in submission text: {name}')
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    expected = expected_files()
    actual = snapshot(DEST, '') if DEST.exists() else {}
    actual = {name.lstrip('/'): data for name, data in actual.items()}
    if args.check:
        if actual != expected:
            raise SystemExit('Submission differs from source; run python3 scripts/build_plugin.py')
    else:
        # Refuse links/special files via snapshot before modifying the generated tree.
        for name in actual.keys() - expected.keys():
            (DEST / name).unlink()
        for name, content in expected.items():
            target = DEST / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
            target.chmod(stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    print(f'{len(expected)} submission files match canonical source' if args.check else f'Built {len(expected)} submission files in plugin/')


if __name__ == '__main__':
    main()
