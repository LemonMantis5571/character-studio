"""Validate the distributable character skills without generating images."""
import argparse
import ast
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ('character-render', 'character-references')
PROFILES = {'ruins-at-dusk', 'lantern-noir'}


def load_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def check():
    plugin = load_json(ROOT / 'plugin.json')
    cursor = load_json(ROOT / '.cursor-plugin/plugin.json')
    claude = load_json(ROOT / '.claude-plugin/plugin.json')
    marketplace = load_json(ROOT / '.claude-plugin/marketplace.json')
    assert plugin['name'] == cursor['name'] == claude['name'] == 'character-studio'
    assert plugin['version'] == cursor['version'] == claude['version']
    assert re.fullmatch(r'\d+\.\d+\.\d+', plugin['version'])
    assert plugin['license'] == cursor['license'] == claude['license'] == 'MIT'
    assert cursor['skills'] == './skills/'
    assert marketplace['name'] == 'character-studio' and marketplace['owner']['name']
    assert len(marketplace['plugins']) == 1
    entry = marketplace['plugins'][0]
    assert entry['name'] == claude['name'] and entry['source'] == './'
    assert (ROOT / entry['source'] / '.claude-plugin/plugin.json').is_file()
    assert {p.name for p in (ROOT / 'skills').iterdir() if p.is_dir()} == set(SKILLS)
    for name in SKILLS:
        skill = ROOT / 'skills' / name
        text = (skill / 'SKILL.md').read_text(encoding='utf-8')
        header = re.match(r'\A---\n(.*?)\n---\n', text, re.S)
        assert header, f'{name}: missing frontmatter'
        metadata = yaml.safe_load(header.group(1))
        assert metadata['name'] == name and metadata['description'].strip()
        ui = yaml.safe_load((skill / 'agents/openai.yaml').read_text(encoding='utf-8'))
        assert '$' + name in ui['interface']['default_prompt']
        profiles = load_json(skill / 'references/style-profiles.json')
        assert set(profiles) == PROFILES
        packaged_images = set((skill / 'assets/styles').glob('*.png'))
        assert packaged_images == {skill / p['example_image'] for p in profiles.values()}
        for profile in profiles.values():
            asset = (skill / profile['example_image']).resolve()
            assert asset.is_relative_to(skill.resolve()) and asset.is_file()
            assert profile['example_subject'] == 'Limona, the red-haired mantis'
            assert hashlib.sha256(asset.read_bytes()).hexdigest() == profile['example_sha256']
            if profile.get('source_transfer_template'):
                recipe = (skill / profile['source_transfer_template']).resolve()
                assert recipe.is_relative_to(skill.resolve()) and recipe.is_file()
        schema = load_json(skill / 'templates/scene.schema.json')
        named = set(schema['properties']['style_profile']['enum']) - {None, '', 'source', 'auto'}
        assert named == PROFILES
        other = next(s for s in SKILLS if s != name)
        for path in skill.rglob('*'):
            if not path.is_file():
                continue
            if path.suffix in ('.md', '.json', '.yaml', '.yml'):
                contents = path.read_text(encoding='utf-8-sig')
                assert other not in contents, f'{path}: dependency on sibling skill'
            if path.suffix == '.json':
                load_json(path)
            if path.suffix == '.py':
                ast.parse(path.read_text(encoding='utf-8-sig'), filename=str(path))
    for path in ROOT.rglob('*.md'):
        if '.git' in path.parts:
            continue
        text = path.read_text(encoding='utf-8')
        for target in re.findall(r'!?\[[^\]]*\]\(([^\s)]+)\)', text):
            if re.match(r'[a-z]+://', target) or target.startswith('#'):
                continue
            local = target.split('#', 1)[0]
            if local:
                assert (path.parent / local).exists(), f'{path}: broken link {target}'
    print('PASS: manifests, both skill entry points, Limona assets, profile schemas, independent packaging, Python syntax and local Markdown links.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--unit-tests', action='store_true', help='Run existing local-tool tests for each independent package.')
    args = parser.parse_args()
    check()
    if args.unit_tests:
        for name in SKILLS:
            print(f'Checking local tools: {name}', flush=True)
            subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', str(ROOT / 'skills' / name / 'evals'), '-q'], cwd=ROOT, check=True)


if __name__ == '__main__':
    main()
