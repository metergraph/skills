"""Produce a deterministic hosted plugin from shared skills and host-specific files."""
import io
import json
import re
import zipfile

from build_plugin import ROOT, snapshot

SHARED = ('metergraph-feature', 'metergraph-evidence')
TOOLS = set("""
get_workspace_context get_capabilities list_routes get_usage get_usage_aggregates
get_ingestion_health list_incidents query_traces get_decision_summary
list_classified_workloads get_workload_readiness get_model_readiness
list_analysis_runs get_analysis_run list_reports get_report get_suite_results
list_experiments get_experiment estimate_experiment
""".split())


def expected_files():
    host = snapshot(ROOT / 'codex', '')
    files = {}
    for path in ('.codex-plugin/plugin.json', '.mcp.json', 'assets/mark.svg', 'assets/mark-dark.svg'):
        files[path] = host['/' + path]
    for name in ('setup', 'investigate'):
        files[f'skills/metergraph-{name}/SKILL.md'] = host[f'/templates/{name}.md']
    skills = snapshot(ROOT / 'skills', 'skills')
    for name in SHARED:
        path = f'skills/{name}/SKILL.md'
        files[path] = skills[path]
    return files


def validate(files):
    manifest = json.loads(files['.codex-plugin/plugin.json'])
    ext = manifest['extensions']['com.openai']
    ui = manifest['interface']
    prompts = ui['defaultPrompt']
    if (manifest['name'] != 'metergraph' or not re.fullmatch(r'\d+\.\d+\.\d+', manifest['version'])
            or manifest['skills'] != './skills/' or manifest['mcpServers'] != './.mcp.json'
            or ext['onboardingSkill'] != './skills/metergraph-setup/SKILL.md'
            or len(prompts) != 3 or len(set(prompts)) != 3
            or any(not 0 < len(p.strip()) <= 128 for p in prompts)
            or not 0 < len(ui['shortDescription']) <= 30):
        raise ValueError('Invalid Codex manifest or starters')
    origin = 'https://app.metergraph.dev/v1'
    auth = dict(type='oauth', client={'mode': 'dcr'}, baseScopes=['agent:metadata'],
                authorizationUrl=origin+'/oauth/authorize', tokenUrl=origin+'/oauth/token',
                registrationUrl=origin+'/oauth/register')
    server = dict(url=origin+'/agent/mcp', extensions={'com.openai': {'auth': auth}})
    if json.loads(files['.mcp.json']) != {'mcpServers': {'metergraph': server}}:
        raise ValueError('Unexpected server or OAuth grant')
    names = set()
    for path, data in files.items():
        if path.endswith('/SKILL.md'):
            name = path.split('/')[1]
            if not data.decode().startswith(f'---\nname: {name}\ndescription: '):
                raise ValueError(f'Invalid frontmatter in {path}')
            names.update(re.findall(r'\bmetergraph_([a-z_]+)\b', data.decode()))
    if names != TOOLS:
        raise ValueError(f'Check hosted tool coverage: {names ^ TOOLS}')
    cases = ext['review']['test_cases']
    if (len(cases['positive']) != 5 or len(cases['negative']) != 3
            or any(c['tools_triggered'] not in {'metergraph_'+t for t in TOOLS}
                   for c in cases['positive'])):
        raise ValueError('Invalid review cases')
    return manifest['version']


def archive(files):
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w') as z:
        for path, data in sorted(files.items()):
            info = zipfile.ZipInfo(path)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, zipfile.ZIP_DEFLATED)
    return output.getvalue()


def main():
    files = expected_files()
    version = validate(files)
    target = ROOT / 'dist' / f'metergraph-codex-{version}.zip'
    target.parent.mkdir(exist_ok=True)
    data = archive(files)
    if target.is_symlink() or (target.exists() and target.read_bytes() != data):
        raise ValueError('Unexpected existing archive. Rebuild with sh scripts/package.sh first.')
    if not target.exists():
        with target.open('xb') as f:
            f.write(data)
    with zipfile.ZipFile(target) as z:
        if z.testzip() or {p: z.read(p) for p in z.namelist()} != files:
            raise ValueError('Archive failed verification')
    print(target.name)


if __name__ == '__main__':
    main()
