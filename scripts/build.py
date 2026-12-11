#!/usr/bin/env python3
"""Checks skins.yml and builds what is made from it: thumbnails/, skins.json and the list in the README.

    python scripts/build.py              # check, then build (asks pypi.org for the newest version of each skin)
    python scripts/build.py --check      # check only, writes nothing (what a pull request gets)
    python scripts/build.py --online     # also ask GitHub and PyPI whether each repo and package exists

Needs PyYAML and Pillow.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request

import yaml
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Where the files of this repository are read from by the website and by anything else
RAW = 'https://raw.githubusercontent.com/dgtlmoon/changedetection.io-awesome-skin-themes/master'

THUMBNAIL_SIZE = (640, 400)     # width, and the most height. 640 x 400 is a skin's own screenshot.png in changedetection.io
SCREENSHOT_MIN_WIDTH = 1200
SCREENSHOT_MAX_BYTES = 1_500_000

README_START, README_END = '<!-- skins:start -->', '<!-- skins:end -->'

REQUIRED = ('id', 'name', 'description', 'author', 'repo', 'license', 'min_version', 'modes')
OPTIONAL = ('pypi', 'included_in_core_since')
MAX_LENGTH = {'name': 40, 'description': 200, 'author': 80, 'license': 60}

# The one piece of markup a description may have: a link, written [its words](https://its.address). Nothing
# else of markdown is read. What leaves here is never markup: skins.json gets the words and the address as
# separate values ("description_parts"), whoever shows them writes the link itself.
DESCRIPTION_LINK_RE = re.compile(r'\[([^\[\]()]+)\]\(([^()\s]*)\)')
LINK_ADDRESS_RE = re.compile(r'https://[a-z0-9][a-z0-9.-]*\.[a-z]{2,}(/[A-Za-z0-9._~/?#=&%+:@,;-]*)?')
MAX_LINK_ADDRESS, MAX_LINKS = 200, 3


def description_parts(description):
    """A description as its parts in order, [{'text': ...}, {'text': ..., 'url': ...}, ...]: a part with a 'url' is a link."""
    parts, at = [], 0
    for link in DESCRIPTION_LINK_RE.finditer(description):
        if link.start() > at:
            parts.append({'text': description[at:link.start()]})
        parts.append({'text': link.group(1), 'url': link.group(2)})
        at = link.end()
    if at < len(description):
        parts.append({'text': description[at:]})
    return parts


def plain_description(description):
    """The description as it reads, its links as their words alone."""
    return ''.join(part['text'] for part in description_parts(description))


def check(skins, online=False):
    """Every problem found, as a list of sentences. Empty when the file is fine."""
    problems = []
    if not isinstance(skins, list) or not skins:
        return ['skins.yml: "skins" has to be a list with at least one skin in it']

    seen = {}
    for position, skin in enumerate(skins, start=1):
        if not isinstance(skin, dict):
            problems.append(f'skin {position}: is not a set of "key: value" lines')
            continue
        where = f'skin {position} ({skin.get("id", "no id")})'

        for key in REQUIRED:
            if skin.get(key) in (None, '', []):
                problems.append(f'{where}: "{key}" is missing')
        for key in skin:
            if key not in REQUIRED + OPTIONAL:
                problems.append(f'{where}: "{key}" is not a key of this list')

        # Text that is shown on a web page and in a markdown table: one plain line, nothing that is markup
        for key in ('name', 'description', 'author', 'license'):
            value = skin.get(key)
            if value is None:
                continue
            if not isinstance(value, str):
                problems.append(f'{where}: "{key}" has to be text (quote it)')
                continue
            if key == 'description':
                # Its links are checked by themselves, what is left has to be as plain as the other texts
                links = [part for part in description_parts(value) if 'url' in part]
                for link in links:
                    if len(link['url']) > MAX_LINK_ADDRESS or not LINK_ADDRESS_RE.fullmatch(link['url']):
                        problems.append(f'{where}: "description" links to "{link["url"]}", which is not a plain https:// address')
                if len(links) > MAX_LINKS:
                    problems.append(f'{where}: "description" has more than {MAX_LINKS} links')
                value = plain_description(value)
            if re.search(r'[<>|`\[\]\n\r\\]', value):
                problems.append(f'{where}: "{key}" has a character that is not allowed (< > | ` [ ] \\ or a line break)'
                                + (', a link is written [its words](https://its.address)' if key == 'description' else ''))
            elif len(value) > MAX_LENGTH[key]:
                problems.append(f'{where}: "{key}" is longer than {MAX_LENGTH[key]} characters')

        skin_id = skin.get('id')
        if skin_id is not None:
            if not isinstance(skin_id, str) or not re.fullmatch(r'[a-z0-9][a-z0-9-]{1,39}', skin_id):
                problems.append(f'{where}: "id" is 2 to 40 of a-z, 0-9 and "-", as in the name of the skin\'s .yml file')
            elif skin_id in seen:
                problems.append(f'{where}: the id is already used by skin {seen[skin_id]}')
            else:
                seen[skin_id] = position

        repo = skin.get('repo')
        if repo is not None and not (isinstance(repo, str) and re.fullmatch(r'https://(github\.com|gitlab\.com|codeberg\.org)/[\w.-]+/[\w.-]+', repo)):
            problems.append(f'{where}: "repo" is the https address of a repository on github.com, gitlab.com or codeberg.org')

        pypi = skin.get('pypi')
        if pypi is not None and not (isinstance(pypi, str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,98}[A-Za-z0-9]', pypi)):
            problems.append(f'{where}: "pypi" is the name of the package on pypi.org')

        version = skin.get('min_version')
        if version is not None and not re.fullmatch(r'\d+\.\d+\.\d+', str(version)):
            problems.append(f'{where}: "min_version" is a changedetection.io version such as 0.71.2')

        # Only for a skin that comes with changedetection.io itself: the first release that has it
        bundled = skin.get('included_in_core_since')
        if bundled is not None and not re.fullmatch(r'\d+\.\d+\.\d+', str(bundled)):
            problems.append(f'{where}: "included_in_core_since" is the first changedetection.io version that comes with the skin, such as 0.72.0')

        modes = skin.get('modes')
        if modes is not None and (not isinstance(modes, list) or not modes or set(modes) - {'light', 'dark'} or len(set(modes)) != len(modes)):
            problems.append(f'{where}: "modes" is [light], [dark] or [light, dark]')

        if isinstance(skin_id, str) and re.fullmatch(r'[a-z0-9-]+', skin_id):
            problems += [f'{where}: {problem}' for problem in check_screenshots(skin_id)]

        if online and isinstance(repo, str):
            if not exists(repo):
                problems.append(f'{where}: {repo} does not answer')
            if isinstance(pypi, str) and not exists(f'https://pypi.org/pypi/{pypi}/json'):
                problems.append(f'{where}: there is no package "{pypi}" on pypi.org')

    # A picture that no skin of the list uses
    ids = set(seen)
    for name in sorted(os.listdir(os.path.join(ROOT, 'screenshots'))):
        base = name[:-4] if name.endswith('.png') else None
        if base is None or (base not in ids and not (base.endswith('-dark') and base[:-5] in ids)):
            problems.append(f'screenshots/{name}: belongs to no skin of the list (screenshots/<id>.png and screenshots/<id>-dark.png)')
    return problems


def check_screenshots(skin_id):
    problems = []
    for name, needed in ((f'{skin_id}.png', True), (f'{skin_id}-dark.png', False)):
        path = os.path.join(ROOT, 'screenshots', name)
        if not os.path.isfile(path):
            if needed:
                problems.append(f'screenshots/{name} is missing')
            continue
        if os.path.getsize(path) > SCREENSHOT_MAX_BYTES:
            problems.append(f'screenshots/{name} is larger than {SCREENSHOT_MAX_BYTES // 1000} kB')
        try:
            with Image.open(path) as image:
                if image.format != 'PNG':
                    problems.append(f'screenshots/{name} is not a PNG')
                elif image.width < SCREENSHOT_MIN_WIDTH:
                    problems.append(f'screenshots/{name} is {image.width} pixels wide, {SCREENSHOT_MIN_WIDTH} or more is needed')
        except Exception as e:
            problems.append(f'screenshots/{name} cannot be read as a picture ({e})')
    return problems


def exists(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'awesome-skin-themes-check'})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.status == 200
    except (urllib.error.URLError, TimeoutError):
        return False


def pypi_version(package):
    """The newest release of a package on pypi.org, None when it cannot be asked or is not a plain version."""
    request = urllib.request.Request(f'https://pypi.org/pypi/{package}/json', headers={'User-Agent': 'awesome-skin-themes-check'})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            version = json.load(response)['info']['version']
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError):
        return None
    return version if isinstance(version, str) and re.fullmatch(r'\d+(\.\d+){0,3}[A-Za-z0-9.]{0,12}', version) else None


def sha256(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def make_thumbnail(source, target):
    """The picture at the width of THUMBNAIL_SIZE, never cut at the sides. One that is taller than 16:10 loses its bottom."""
    width, max_height = THUMBNAIL_SIZE
    with Image.open(source) as image:
        image = image.convert('RGB')
        image = image.resize((width, max(1, round(image.height * width / image.width))), Image.LANCZOS)
        image.crop((0, 0, width, min(image.height, max_height))).save(target, 'PNG', optimize=True)


def build(skins):
    json_path = os.path.join(ROOT, 'skins.json')
    try:
        with open(json_path, encoding='utf-8') as f:
            before = {skin['id']: skin for skin in json.load(f)['skins']}
    except (OSError, ValueError, KeyError):
        before = {}

    os.makedirs(os.path.join(ROOT, 'thumbnails'), exist_ok=True)
    built, wanted = [], set()
    for skin in skins:
        entry = {
            'id': skin['id'],
            'name': skin['name'],
            # As it reads, for whoever shows plain text. The same with its links apart, for whoever can show a link
            'description': plain_description(skin['description']),
            'description_parts': description_parts(skin['description']),
            'author': skin['author'],
            'repo': skin['repo'],
            'license': skin['license'],
            'min_version': str(skin['min_version']),
            'modes': list(skin['modes']),
            'pypi': skin.get('pypi'),
            # The first changedetection.io that comes with the skin, nothing to install from there on
            'included_in_core_since': str(skin['included_in_core_since']) if skin.get('included_in_core_since') else None,
            # A package is Python that changedetection.io loads, a skin without one is only files to copy
            'install': f"pip install {skin['pypi']}" if skin.get('pypi') else None,
            # Of the skin itself, asked from pypi.org at each build (every day). The last known one when PyPI does not answer.
            'version': (pypi_version(skin['pypi']) or before.get(skin['id'], {}).get('version')) if skin.get('pypi') else None,
        }
        for suffix, key in (('', ''), ('-dark', '_dark')):
            name = f"{skin['id']}{suffix}.png"
            source = os.path.join(ROOT, 'screenshots', name)
            if not os.path.isfile(source):
                continue
            target = os.path.join(ROOT, 'thumbnails', name)
            digest = sha256(source)
            # Only when the picture changed: the same picture gives other bytes with another Pillow
            if not os.path.isfile(target) or before.get(skin['id'], {}).get(f'screenshot{key}_sha256') != digest:
                make_thumbnail(source, target)
            wanted.add(name)
            entry[f'screenshot{key}'] = f'{RAW}/screenshots/{name}'
            entry[f'screenshot{key}_sha256'] = digest
            entry[f'thumbnail{key}'] = f'{RAW}/thumbnails/{name}'
        built.append(entry)

    for name in os.listdir(os.path.join(ROOT, 'thumbnails')):
        if name not in wanted:
            os.remove(os.path.join(ROOT, 'thumbnails', name))

    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump({'format': 1, 'skins': built}, f, indent=2, ensure_ascii=False)
        f.write('\n')

    readme_path = os.path.join(ROOT, 'README.md')
    with open(readme_path, encoding='utf-8') as f:
        readme = f.read()
    start, end = readme.index(README_START) + len(README_START), readme.index(README_END)
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme[:start] + '\n' + readme_list(built) + '\n' + readme[end:])


def readme_list(skins):
    rows = ['| | |', '|---|---|']
    for skin in skins:
        pictures = f'<a href="{skin["repo"]}"><img src="thumbnails/{skin["id"]}.png" width="320" alt="{skin["name"]}"></a>'
        if 'thumbnail_dark' in skin:
            pictures += f'<br><a href="{skin["repo"]}"><img src="thumbnails/{skin["id"]}-dark.png" width="320" alt="{skin["name"]}, dark"></a>'
        modes = {('light',): 'Light', ('dark',): 'Dark'}.get(tuple(skin['modes']), 'Light and dark')
        text = [
            f'**[{skin["name"]}]({skin["repo"]})**' + (f' {skin["version"]}' if skin['version'] else '') + f' by {skin["author"]}',
            ''.join(f'[{part["text"]}]({part["url"]})' if 'url' in part else part['text'] for part in skin['description_parts']),
            f'{modes} · changedetection.io {skin["min_version"]} or newer · {skin["license"]}',
        ]
        how = f'`{skin["install"]}`' if skin['install'] else f'Copy its files into the `skins` folder of your datastore, see [its page]({skin["repo"]})'
        if skin['included_in_core_since']:
            text.append(f'**Included in core since changedetection.io {skin["included_in_core_since"]}**, nothing to install from there on. For an older one: {how}')
        else:
            text.append(how)
        rows.append(f'| {pictures} | {"<br><br>".join(text)} |')
    return '\n'.join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--check', action='store_true', help='check only, write nothing')
    parser.add_argument('--online', action='store_true', help='also ask whether each repo and package exists')
    args = parser.parse_args()

    with open(os.path.join(ROOT, 'skins.yml'), encoding='utf-8') as f:
        data = yaml.safe_load(f)
    skins = data.get('skins') if isinstance(data, dict) else None

    problems = check(skins, online=args.online)
    if problems:
        print('\n'.join(problems))
        return 1
    print(f'{len(skins)} skin(s), all fine')
    if not args.check:
        build(skins)
    return 0


if __name__ == '__main__':
    sys.exit(main())
