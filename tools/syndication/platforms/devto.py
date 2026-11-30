"""dev.to, through Forem's v1 REST API.

Everything is one endpoint with an api-key header. The article body goes over
as Markdown, which is why portable.py exists and why nothing here reshapes
content.
"""

from __future__ import annotations

import logging
import re
from collections.abc import Mapping

from ..portable import Dialect, TransformError
from .base import Article, MissingCredentials, Remote, request, slugify_tag

log = logging.getLogger("syndication.devto")

API = "https://dev.to/api"

# dev.to allows four tags, and they have to be plain alphanumerics.
MAX_TAGS = 4

# A backslash before ASCII punctuation: what CommonMark treats as an escape.
MARKDOWN_ESCAPE = re.compile(r"\\[!-/:-@\[-`{-~]")

# Backslash-punctuation commands that KaTeX also knows by a letters-only name.
KATEX_WORDS = {
    r"\,": r"\thinspace ",
    r"\:": r"\medspace ",
    r"\>": r"\medspace ",
    r"\;": r"\thickspace ",
    r"\!": r"\negthinspace ",
    r"\{": r"\lbrace ",
    r"\}": r"\rbrace ",
    r"\|": r"\Vert ",
}


def _katex(tex: str, inline: bool = False) -> str:
    """Forem's math is a Liquid block tag; it does not read $$ or $."""
    # The body goes through Liquid, so {{ or {% inside the LaTeX would be
    # read as template syntax rather than reaching KaTeX.
    if "{{" in tex or "{%" in tex:
        raise TransformError(f"LaTeX contains Liquid syntax ({{{{ or {{%): {tex[:70]}")

    # Forem applies Markdown's backslash escapes before KaTeX sees the tag, so
    # the row break \\ arrives as a lone \ and a matrix collapses into one row.
    # \cr is KaTeX's other row break, with no punctuation to escape.
    tex = re.sub(r"\\\\\s*", r"\\cr ", tex)
    # Spacing and delimiter shorthands have spelled-out KaTeX equivalents
    # with no punctuation, so swap those in. The trailing space keeps the
    # command name from running into a letter that follows it.
    tex = re.sub(r"\\[,:>;!{}|]", lambda m: KATEX_WORDS[m.group(0)], tex)
    # Any other backslash-punctuation (\%, \_, \# ...) would be eaten the same
    # way; refuse it rather than publish a formula that renders wrong.
    if escaped := MARKDOWN_ESCAPE.search(tex):
        raise TransformError(
            f"LaTeX {escaped.group(0)!r} would lose its backslash to dev.to's "
            f"Markdown escapes: {tex[:70]}"
        )
    return "{% katex" + (" inline" if inline else "") + " %}" + tex + "{% endkatex %}"


# Forem renders body_markdown through Liquid, so this is a real embed rather
# than a literal. lint.py lets a {% through only for the platform that asked.
DIALECT = Dialect(
    name="devto",
    youtube=lambda video_id, caption: "{% embed https://youtu.be/" + video_id + " %}",
    # Forem has no Mermaid renderer, so the fence degrades to a code block.
    mermaid=False,
    math=_katex,
    inline_math=lambda tex: _katex(tex, inline=True),
)


class DevTo:
    name = "devto"
    dialect = DIALECT
    liquid_tags = True
    supports_drafts = True

    def __init__(self) -> None:
        self._key = ""
        self._organization = None
        self._mine: dict[str, Remote] | None = None

    def configure(self, env: Mapping[str, str]) -> None:
        self._key = (env.get("DEVTO_API_KEY") or "").strip()
        if not self._key:
            raise MissingCredentials("DEVTO_API_KEY is not set")
        organization = (env.get("DEVTO_ORGANIZATION_ID") or "").strip()
        self._organization = int(organization) if organization else None

    def _headers(self) -> dict[str, str]:
        return {"api-key": self._key}

    def tags(self, tags: tuple[str, ...]) -> str:
        """Normalise tags, and say so when normalising loses one.

        dev.to strips everything but letters and digits, so "C" and a future
        "C++" both arrive as "c". Dropping the second silently would leave an
        article quietly less tagged than its author wrote it.
        """
        seen: dict[str, str] = {}
        for tag in tags:
            slug = slugify_tag(tag).replace("-", "")
            if not slug:
                continue
            if slug in seen and seen[slug] != tag:
                log.warning(
                    "dev.to: tags %r and %r both normalise to %r; keeping one",
                    seen[slug],
                    tag,
                    slug,
                )
                continue
            seen[slug] = tag
        return ",".join(list(seen)[:MAX_TAGS])

    def payload(self, article: Article) -> dict:
        body = {
            "title": article.title,
            "body_markdown": article.body,
            "published": article.published,
            "canonical_url": article.canonical_url,
            "description": article.description,
            "tags": self.tags(article.tags),
        }
        if article.cover_url:
            body["main_image"] = article.cover_url
        if self._organization is not None:
            body["organization_id"] = self._organization
        return {"article": body}

    def create(self, article: Article) -> Remote:
        data = request(
            "POST", f"{API}/articles", headers=self._headers(),
            payload=self.payload(article),
        )
        return Remote(id=str(data["id"]), url=data["url"])

    def update(self, remote_id: str, article: Article) -> Remote:
        data = request(
            "PUT", f"{API}/articles/{remote_id}", headers=self._headers(),
            payload=self.payload(article),
        )
        return Remote(id=str(data["id"]), url=data["url"])

    def find_existing(self, canonical_url: str) -> Remote | None:
        """Ask dev.to which of my articles already claims this canonical URL.

        This is what makes a lost syndication.json harmless, and it is not
        optional: dev.to rejects a canonical_url that another of your articles
        already uses, so creating blind would fail anyway.
        """
        if self._mine is None:
            # Built locally and only published to self._mine once the whole
            # walk succeeded. A half-read list cached as if it were complete
            # would answer "no such article" for everything it never reached,
            # and every one of those would then be created a second time.
            found: dict[str, Remote] = {}
            for page in range(1, 11):
                articles = request(
                    "GET",
                    f"{API}/articles/me/all?per_page=100&page={page}",
                    headers=self._headers(),
                )
                for item in articles or []:
                    url = item.get("canonical_url")
                    if url:
                        found[url.rstrip("/")] = Remote(
                            id=str(item["id"]), url=item["url"]
                        )
                if len(articles or []) < 100:
                    break
            self._mine = found
        return self._mine.get(canonical_url.rstrip("/"))
