"""Offline regression checks for the two plugin distributions."""
import io
import json
import re
import shutil
import unittest
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import build_codex as codex
import build_plugin as claude


class PluginTests(unittest.TestCase):
    def setUp(self):
        self.files = codex.expected_files()

    def test_claude_installation_stays_with_the_user(self):
        files = claude.expected_files()
        manifest = json.loads(files['.claude-plugin/plugin.json'])
        self.assertEqual(manifest['privacyPolicyUrl'], 'https://www.metergraph.dev/privacy')
        self.assertIn(b'https://www.metergraph.dev/docs/start/first-trace/', files['README.md'])
        for name, data in files.items():
            if name.endswith('.md'):
                text = ' '.join(data.decode().lower().split())
                self.assertNotRegex(text, r'`metergraph (?:setup\b|skills? install\b)', name)
                self.assertNotRegex(text, r'\b(?:npx|npm|brew|pipx?)\b[^.\n]{0,80}\bmetergraph-cli\b', name)
                self.assertNotIn('/plugin install metergraph', text, name)

    def test_claude_http_and_workflow_parity(self):
        other = claude.expected_files()
        url = json.loads(self.files['.mcp.json'])['mcpServers']['metergraph']['url']
        self.assertEqual(json.loads(other['.mcp.json']),
                         {'mcpServers': {'metergraph': {'type': 'http', 'url': url}}})
        for name in ('setup', 'investigate'):
            path = f'skills/metergraph-{name}/SKILL.md'
            hosted = other[path].split(b'## Separately configured')[0]
            self.assertEqual(set(re.findall(rb'metergraph_[a-z_]+', self.files[path])),
                             set(re.findall(rb'metergraph_[a-z_]+', hosted)))

    def test_claude_build_rejects_extra_authority(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for directory in ('.claude-plugin', 'skills', 'claude', 'codex'):
                shutil.copytree(claude.ROOT / directory, root / directory)
            for name in ('LICENSE', 'PLUGIN_README.md'):
                shutil.copy(claude.ROOT / name, root / name)
            config = json.loads((claude.ROOT / '.mcp.json').read_bytes())
            with patch.object(claude, 'ROOT', root):
                for change in ({'command': 'example'}, {'headers': {'Authorization': 'example'}},
                               {'url': 'https://example.org/mcp'}):
                    bad = dict(config['mcpServers']['metergraph'], **change)
                    (root / '.mcp.json').write_text(json.dumps({'mcpServers': {'metergraph': bad}}))
                    with self.assertRaisesRegex(ValueError, 'hosted Metergraph'):
                        claude.expected_files()

    def test_shared_workflows(self):
        other = claude.expected_files()
        for name in codex.SHARED:
            key = f'skills/{name}/SKILL.md'
            if name == 'metergraph-evidence':
                self.assertTrue(other[key].startswith(self.files[key].rstrip()))
            self.assertEqual(self.files[key], (codex.ROOT / key).read_bytes())

    def test_claude_directory_is_hosted_only(self):
        files = claude.expected_files()
        self.assertEqual(json.loads(files['.claude-plugin/plugin.json'])['version'], '0.9.4')
        skills = {f'skills/metergraph-{s}/SKILL.md' for s in ('setup', 'feature', 'investigate', 'evidence')}
        self.assertEqual(set(files), skills | {'.mcp.json', '.claude-plugin/plugin.json',
                                              '.claude-plugin/icon.png', 'LICENSE.txt', 'README.md'})
        tools = set()
        for path in skills:
            text = files[path].decode()
            self.assertTrue(text.startswith(f"---\nname: {path.split('/')[1]}\ndescription: "))
            self.assertIn('wait for explicit approval', text)
            self.assertNotRegex(text.lower(), r'https?://|docker|\.env|/bin/|\x60{3}|metergraph-local-bundle')
            tools.update(re.findall(r'\bmetergraph_([a-z_]+)\b', text))
        self.assertEqual(tools, codex.TOOLS)

    def test_deterministic_package(self):
        codex.validate(self.files)
        data = codex.archive(self.files)
        self.assertEqual(data, codex.archive(dict(reversed(list(self.files.items())))))
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual({k: z.read(k) for k in z.namelist()}, self.files)
            self.assertEqual(len(z.namelist()), 8)

    def test_reject_scope_and_endpoint_changes(self):
        for original, replacement in [(b'agent:metadata', b'agent:read'),
                                      (b'app.metergraph.dev', b'example.com')]:
            files = dict(self.files)
            files['.mcp.json'] = files['.mcp.json'].replace(original, replacement)
            with self.assertRaises(ValueError):
                codex.validate(files)

    def test_reject_unknown_tool(self):
        key = 'skills/metergraph-feature/SKILL.md'
        self.files[key] += b'\nmetergraph_start_experiment'
        with self.assertRaises(ValueError):
            codex.validate(self.files)

    def test_empty_workspace_guard(self):
        feature = self.files['skills/metergraph-feature/SKILL.md'].decode()
        evidence = self.files['skills/metergraph-evidence/SKILL.md'].decode()
        self.assertIn('skip suite calls entirely', feature)
        self.assertIn('If empty, stop the report path', evidence)
        self.assertIn('without both IDs', evidence)

    def test_listing_and_workflows(self):
        prompts = json.loads(self.files['.codex-plugin/plugin.json'])['interface']['defaultPrompt']
        for topic, prompt in zip(['evals', 'fine-tuning', 'Langfuse'], prompts):
            self.assertIn(topic, prompt)
        evidence = self.files['skills/metergraph-evidence/SKILL.md'].decode()
        for phrase in ('metergraph_get_analysis_run with its run_id',
                       'metergraph_get_report with analysis_id',
                       'same analysis_id and its workload_id', 'null suite'):
            self.assertIn(phrase, evidence)
        setup = self.files['skills/metergraph-setup/SKILL.md'].decode()
        for phrase in ('Sign up', 'unexpected workspace', 'even without traces'):
            self.assertIn(phrase, setup)


if __name__ == '__main__':
    unittest.main()
