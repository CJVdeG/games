"""Build this repository's project directory and standalone Worker assets."""
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
import re
import shutil
from tempfile import TemporaryDirectory

from directory_nav import add_directory_link

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_SLOT = '__DIRECTORY_CATALOG__'
SLUG = re.compile('[a-z0-9]+(?:-[a-z0-9]+)*')
EXCLUDED = {'directory', 'scripts', 'tests', 'tools', 'node_modules'}


class PageInfo(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_title = False
        self.title = ''
        self.description = ''

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == 'title':
            self.in_title = True
        if tag == 'meta' and values.get('name') == 'description':
            self.description = values.get('content', '')

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def copy_file(source, destination):
    if source.is_symlink() or not source.is_file():
        raise ValueError(f'Expected a regular public file: {source.name}')
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)


def copy_public_tree(source, destination):
    if source.is_symlink():
        raise ValueError(f'Linked public directory: {source.name}')
    for child in sorted(source.iterdir()):
        if child.name.startswith('.') or child.name in EXCLUDED:
            continue
        if child.is_symlink():
            raise ValueError(f'Linked public asset: {child.name}')
        if child.is_dir():
            copy_public_tree(child, destination / child.name)
        else:
            copy_file(child, destination / child.name)


def read_card(project):
    file = project / 'listing.json'
    if file.is_symlink():
        raise ValueError('Linked listing metadata')
    return json.loads(file.read_text()) if file.is_file() else {}


def publish_project(project, output):
    card = read_card(project)
    target = output / project.name
    if (project / 'dist/index.html').is_file():
        copy_public_tree(project / 'dist', target)
    elif 'publicFiles' in card:
        for name in card['publicFiles']:
            if not isinstance(name, str) or not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_.-]*', name):
                raise ValueError('Use root filenames for publicFiles, or supply a dist directory')
            copy_file(project / name, target / name)
    else:
        return None
    for html_page in target.rglob('*'):
        if html_page.is_file() and html_page.suffix.lower() in ('.html', '.htm'):
            add_directory_link(html_page, 'Games Arcade', 'https://games.chrisdegruijter.com/')
    page = PageInfo()
    page.feed((target / 'index.html').read_text())
    return {'slug': project.name, 'title': card.get('title') or page.title.strip() or project.name,
            'description': card.get('description', page.description),
            'image': card.get('image'), 'tag': card.get('tag', '')}


def build(output):
    copy_public_tree(ROOT / 'directory', output)
    entries = []
    for project in sorted(ROOT.iterdir()):
        if project.name in EXCLUDED or not SLUG.fullmatch(project.name) or project.is_symlink() or not project.is_dir():
            continue
        entry = publish_project(project, output)
        if entry:
            entries.append(entry)
    for item in entries:
        image = item['image']
        if image and (not image.startswith('/') or image.startswith('//') or
                      '..' in PurePosixPath(image).parts or not (output / image[1:]).is_file()):
            raise ValueError(f"Missing local cover for {item['slug']}")
    page = output / 'index.html'
    template = page.read_text()
    if template.count(TEMPLATE_SLOT) != 1:
        raise ValueError('Directory template requires one catalog slot')
    payload = json.dumps(entries, ensure_ascii=False).replace('<', r'\u003c')
    links = ''.join(f'<li><a href="/{item["slug"]}/">{escape(item["title"])}</a></li>' for item in entries)
    page.write_text(template.replace('<!-- project-links -->', '<ul>' + links + '</ul>')
                    .replace(TEMPLATE_SLOT, payload))
    print(f'Built directory with {len(entries)} entries.')


def main():
    destination = ROOT / '.site'
    with TemporaryDirectory(dir=ROOT, prefix='.build-') as temp:
        output = Path(temp) / 'public'
        output.mkdir()
        build(output)
        if destination.exists():
            destination.rename(Path(temp) / 'previous')
        output.rename(destination)


if __name__ == '__main__':
    main()
