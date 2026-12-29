#!/usr/bin/env python3
"""Responsive listing and hero images: WebP variants plus <picture> markup.

JPEG originals stay in place as the fallback. Builders call picture_html()
so cards and listing galleries pick up WebP files when they exist.
"""
from __future__ import annotations

import html
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
CARD_WIDTHS = (480, 800, 1280)
GALLERY_WIDTHS = (800, 1280)
THUMB_WIDTHS = (240, 480)
HERO_WIDTHS = (800, 1280, 1920, 2560)
JPEG_RE = re.compile(r"\.(jpe?g)$", re.I)


def _esc(value):
    return html.escape("" if value is None else str(value), quote=True)


def _local_path(src):
    if not isinstance(src, str):
        return ""
    value = src.strip()
    if not value or value.startswith(("http://", "https://", "//")):
        return ""
    return value.lstrip("/")


def _abs_src(src, root_slash=False):
    path = _local_path(src)
    if not path:
        return src.strip() if isinstance(src, str) else ""
    return "/" + path if root_slash or str(src).startswith("/") else path


def stem_of(src):
    path = _local_path(src) or (src.strip() if isinstance(src, str) else "")
    return JPEG_RE.sub("", path)


def webp_path(src, width=None):
    stem = stem_of(src)
    if not stem:
        return ""
    if width:
        return f"{stem}-{int(width)}.webp"
    return f"{stem}.webp"


def file_exists(rel):
    path = _local_path(rel)
    return bool(path) and os.path.isfile(os.path.join(HERE, path))


def existing_webp_srcset(src, widths, root_slash=False):
    parts = []
    seen = set()
    for width in widths:
        rel = webp_path(src, width)
        if rel and file_exists(rel) and width not in seen:
            parts.append(f"{_abs_src(rel, root_slash)} {int(width)}w")
            seen.add(width)
    full = webp_path(src)
    if full and file_exists(full):
        # Full-size WebP keeps the original pixel width when it is known
        # from a matching JPEG; otherwise advertise the largest named width.
        label = max(widths) if widths else 1280
        jpg = _local_path(src)
        jpg_abs = os.path.join(HERE, jpg) if jpg else ""
        if jpg_abs and os.path.isfile(jpg_abs):
            try:
                from PIL import Image

                with Image.open(jpg_abs) as image:
                    label = image.size[0]
            except Exception:
                pass
        if label not in seen:
            parts.append(f"{_abs_src(full, root_slash)} {int(label)}w")
    return ", ".join(parts)


def picture_html(
    src,
    alt,
    *,
    width,
    height,
    loading="lazy",
    fetchpriority=None,
    sizes="(max-width: 640px) 92vw, 360px",
    widths=CARD_WIDTHS,
    root_slash=False,
    img_class="",
):
    """Return a <picture> with WebP srcset when variants exist, else a plain img."""
    local = _abs_src(src, root_slash)
    attrs = [
        f'src="{_esc(local)}"',
        f'alt="{_esc(alt)}"',
        f'width="{int(width)}"',
        f'height="{int(height)}"',
        'decoding="async"',
    ]
    if loading:
        attrs.append(f'loading="{_esc(loading)}"')
    if fetchpriority:
        attrs.append(f'fetchpriority="{_esc(fetchpriority)}"')
    if img_class:
        attrs.append(f'class="{_esc(img_class)}"')
    img = "<img " + " ".join(attrs) + " />"
    srcset = existing_webp_srcset(src, widths, root_slash=root_slash or str(src).startswith("/"))
    if not srcset:
        return img
    return (
        "<picture>"
        f'<source type="image/webp" srcset="{_esc(srcset)}" sizes="{_esc(sizes)}" />'
        f"{img}</picture>"
    )


def hero_picture_html():
    """Homepage LCP hero. JPEG stays as the fallback."""
    srcset = existing_webp_srcset("images/hero/york-hero.jpg", HERO_WIDTHS, root_slash=False)
    img = (
        '<img src="images/hero/york-hero.jpg" alt="Pennsylvania farmland valley at sunset" '
        'width="2560" height="1707" fetchpriority="high" decoding="async" />'
    )
    if not srcset:
        webp = "images/hero/york-hero.webp"
        if file_exists(webp):
            return (
                "<picture>"
                f'<source srcset="{webp}" type="image/webp" />'
                f"{img}</picture>"
            )
        return img
    return (
        "<picture>"
        f'<source type="image/webp" srcset="{_esc(srcset)}" sizes="100vw" />'
        f"{img}</picture>"
    )
