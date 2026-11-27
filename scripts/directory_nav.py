"""Add directory navigation to published pages without rewriting their contents."""
from html import escape
from html.parser import HTMLParser


VOID = frozenset("area base br col embed hr img input link meta param source track wbr".split())


def unavailable(tag, attrs):
    flags = ('hidden', 'inert')
    hidden_aria = (attrs.get('aria-hidden') or '').strip().lower() == 'true'
    return (tag in ('template', 'noscript') or any(flag in attrs for flag in flags)
            or hidden_aria or (tag in ('details', 'dialog') and 'open' not in attrs))


class Navigation(HTMLParser):
    def __init__(self, html, origin):
        super().__init__()
        self.origin = origin.rstrip('/')
        self.lines = [0, *(i + 1 for i, char in enumerate(html) if char == '\n')]
        self.header = self.body = self.content = None
        self.in_header = False
        self.excluded = []
        self.marked = []
        self.existing = []
        self.feed(html)
        self.close()

    def source_position(self):
        line, column = self.getpos()
        return self.lines[line - 1] + column

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if self.excluded or unavailable(tag, values):
            if tag not in VOID:
                self.excluded.append(tag)
            return
        start = self.source_position()
        end = start + len(self.get_starttag_text())
        if tag == 'header':
            self.in_header = True
            if self.header is None:
                self.header = end
        elif tag == 'body':
            self.body = end
        elif self.content is None and tag not in ('html', 'head', 'title', 'base', 'meta', 'link', 'style', 'script'):
            self.content = start
        if tag == 'a' and self.in_header:
            if 'data-directory-home' in values:
                self.marked.append((start, end, attrs))
            elif values.get('href') in ('/', self.origin, self.origin + '/'):
                self.existing.append((start, end, attrs))

    def handle_endtag(self, tag):
        if self.excluded:
            if tag in self.excluded:
                while self.excluded.pop() != tag:
                    pass
            return
        if tag == 'header':
            self.in_header = False
        elif tag == 'html' and self.content is None:
            self.content = self.source_position()


def local_anchor(attrs):
    retained = [
        name if value is None else f'{name}="{escape(value, quote=True)}"'
        for name, value in attrs if name != 'href'
    ]
    return '<a ' + ' '.join(['href="/"', *retained]) + '>'


def add_directory_link(page, label, origin):
    html = page.read_bytes().decode('utf-8')
    nav = Navigation(html, origin)
    anchors = nav.marked or nav.existing
    if anchors:
        for start, end, attrs in reversed(anchors):
            if dict(attrs).get('href') != '/':
                html = html[:start] + local_anchor(attrs) + html[end:]
    else:
        link = (f'<a data-directory-home href="/" style="display:inline-block;'
                'padding:.5em .8em;color:inherit;font:inherit;text-decoration:underline">'
                f'<span aria-hidden="true">&lsaquo;</span> {escape(label)}</a>')
        insertion = next((i for i in (nav.header, nav.body, nav.content) if i is not None), len(html))
        addition = link if nav.header is not None else '<header>' + link + '</header>'
        html = html[:insertion] + addition + html[insertion:]
    page.write_bytes(html.encode('utf-8'))
