import os
import re
import time
from pathlib import Path
from datetime import date, datetime
from typing import Optional

import frontmatter
import markdown
import nh3
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.base import BaseHTTPMiddleware

# ── Config ────────────────────────────────────────────────────────────────────

POSTS_DIR       = Path(os.getenv("POSTS_DIR", "posts")).resolve()
BLOG_TITLE      = os.getenv("BLOG_TITLE", "my blog")
BLOG_AUTHOR     = os.getenv("BLOG_AUTHOR", "")
BLOG_DESCRIPTION= os.getenv("BLOG_DESCRIPTION", "")
BLOG_LANG       = os.getenv("BLOG_LANG", "en")

# Max markdown file size accepted (1 MB)
MAX_POST_BYTES  = int(os.getenv("MAX_POST_BYTES", str(1 * 1024 * 1024)))

# Slug: lowercase letters, digits, hyphens only; 1–100 chars
SLUG_RE = re.compile(r'^[a-z0-9][a-z0-9\-]{0,98}[a-z0-9]$|^[a-z0-9]$')

MD_EXTENSIONS = [
    "markdown.extensions.fenced_code",
    "markdown.extensions.codehilite",
    "markdown.extensions.tables",
    "markdown.extensions.toc",
    "markdown.extensions.nl2br",
    "markdown.extensions.smarty",
    "pymdownx.tilde",       # ~~strikethrough~~
]

MD_EXTENSION_CONFIGS = {
    "codehilite": {
        "css_class": "codehilite",
        "guess_lang": False,
        "noclasses": False,
    },
    "smarty": {
        "smart_dashes": True,
        "smart_quotes": False,
    },
}

ALLOWED_TAGS = {
    "p", "br", "hr",
    "h1", "h2", "h3", "h4", "h5", "h6",
    "strong", "em", "del", "s",
    "a", "img",
    "ul", "ol", "li",
    "blockquote",
    "pre", "code", "kbd",
    "table", "thead", "tbody", "tr", "th", "td",
    "div", "span",
    "details", "summary",
}

ALLOWED_ATTRIBUTES = {
    "a":   {"href", "title"},
    "img": {"src", "alt", "title", "width", "height"},
    "*":   {"class", "id"},
    "td":  {"align"},
    "th":  {"align"},
}

# ── In-memory cache ───────────────────────────────────────────────────────────
# Stores {path_str: (mtime_float, parsed_dict)}
# Re-parses only when the file's mtime changes — zero overhead on repeated reads.

_post_cache: dict[str, tuple[float, dict]] = {}


def _cached_parse(path: Path) -> Optional[dict]:
    key = str(path)
    try:
        mtime = path.stat().st_mtime
    except OSError:
        return None

    if key in _post_cache and _post_cache[key][0] == mtime:
        return _post_cache[key][1]

    result = _parse_post_uncached(path)
    if result is not None:
        _post_cache[key] = (mtime, result)
    return result


# ── Security middleware ───────────────────────────────────────────────────────

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"]  = "nosniff"
        response.headers["X-Frame-Options"]         = "DENY"
        response.headers["Referrer-Policy"]         = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"]      = "geolocation=(), microphone=(), camera=()"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "style-src 'self' 'unsafe-inline'; "
            "script-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "font-src 'self'; "
            "frame-ancestors 'none';"
        )
        return response

# ── App ───────────────────────────────────────────────────────────────────────

app = FastAPI(docs_url=None, redoc_url=None)
app.add_middleware(SecurityHeadersMiddleware)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


# ── Custom error handlers (HTML instead of JSON) ──────────────────────────────

@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return templates.TemplateResponse("error.html", {
        "request":    request,
        "blog_title": BLOG_TITLE,
        "blog_lang":  BLOG_LANG,
        "code":       404,
        "message":    "page not found.",
    }, status_code=404)

@app.exception_handler(500)
async def server_error_handler(request: Request, exc):
    return templates.TemplateResponse("error.html", {
        "request":    request,
        "blog_title": BLOG_TITLE,
        "blog_lang":  BLOG_LANG,
        "code":       500,
        "message":    "something went wrong.",
    }, status_code=500)


# ── Helpers ───────────────────────────────────────────────────────────────────

def safe_slug(slug: str) -> Optional[Path]:
    """Validate slug format, then resolve to an absolute path inside POSTS_DIR."""
    if not SLUG_RE.match(slug):
        return None

    candidate = (POSTS_DIR / f"{slug}.md").resolve()
    try:
        candidate.relative_to(POSTS_DIR)
    except ValueError:
        return None

    return candidate


def sanitize_html(raw_html: str) -> str:
    return nh3.clean(
        raw_html,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        link_rel=None,
        strip_comments=True,
    )


def _parse_post_uncached(path: Path) -> Optional[dict]:
    # Reject oversized files before reading into memory
    try:
        if path.stat().st_size > MAX_POST_BYTES:
            return None
    except OSError:
        return None

    try:
        post = frontmatter.load(str(path))
    except Exception:
        return None

    meta     = post.metadata
    title    = meta.get("title") or path.stem.replace("-", " ")
    raw_date = meta.get("date", None)

    if isinstance(raw_date, date):
        post_date = raw_date
        date_str  = raw_date.strftime("%Y-%m-%d")
    elif isinstance(raw_date, str):
        try:
            post_date = datetime.strptime(raw_date, "%Y-%m-%d").date()
            date_str  = raw_date
        except ValueError:
            post_date = date.min
            date_str  = raw_date
    else:
        post_date = date.min
        date_str  = ""

    raw_html  = markdown.markdown(
        post.content,
        extensions=MD_EXTENSIONS,
        extension_configs=MD_EXTENSION_CONFIGS,
    )
    body_html = sanitize_html(raw_html)

    return {
        "slug":        path.stem,
        "title":       title,
        "date":        post_date,
        "date_str":    date_str,
        "description": meta.get("description", ""),
        "draft":       meta.get("draft", False),
        "body_html":   body_html,
    }


def get_all_posts(include_drafts: bool = False) -> list[dict]:
    posts = []
    for md_file in POSTS_DIR.glob("*.md"):
        post = _cached_parse(md_file)
        if post and (include_drafts or not post["draft"]):
            posts.append(post)
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    posts = get_all_posts()
    return templates.TemplateResponse("index.html", {
        "request":          request,
        "posts":            posts,
        "blog_title":       BLOG_TITLE,
        "blog_author":      BLOG_AUTHOR,
        "blog_description": BLOG_DESCRIPTION,
        "blog_lang":        BLOG_LANG,
    })


@app.get("/{slug}", response_class=HTMLResponse)
async def post(request: Request, slug: str):
    md_file = safe_slug(slug)

    if md_file is None or not md_file.exists():
        raise HTTPException(status_code=404)

    post_data = _cached_parse(md_file)
    if not post_data or post_data["draft"]:
        raise HTTPException(status_code=404)

    return templates.TemplateResponse("post.html", {
        "request":     request,
        "post":        post_data,
        "blog_title":  BLOG_TITLE,
        "blog_author": BLOG_AUTHOR,
        "blog_lang":   BLOG_LANG,
    })
