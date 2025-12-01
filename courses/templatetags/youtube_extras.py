from django import template
from urllib.parse import parse_qs, urlparse
import re

register = template.Library()


def _build_embed_url(video_id: str | None) -> str:
    """Return the canonical embed URL when given a raw video id."""
    if not video_id:
        return ''
    # Strip any stray URL fragments or parameters that slipped through.
    cleaned_id = re.sub(r'[^A-Za-z0-9_-]', '', video_id)
    if not cleaned_id:
        return ''
    return f'https://www.youtube.com/embed/{cleaned_id}'


@register.filter
def youtube_embed_url(value):
    """
    Converts a standard YouTube URL to an embeddable URL.
    """
    if not value:
        return ''
    # Trim whitespace or accidental wrapping quotes that may be stored in admin.
    if isinstance(value, str):
        value = value.strip().strip('"').strip("'")
        if not value:
            return ''

        # If an entire iframe snippet was pasted, try to extract the src attribute.
        iframe_match = re.search(
            r'<iframe[^>]+src=["\']([^"\']+)["\'][^>]*>', value, re.IGNORECASE)
        if iframe_match:
            value = iframe_match.group(1)
            if not value:
                return ''

    parsed = urlparse(value)

    # Handle youtu.be short links: https://youtu.be/<id>
    if parsed.netloc.endswith('youtu.be'):
        video_id = parsed.path.lstrip('/')
        embed_url = _build_embed_url(video_id)
        if embed_url:
            return embed_url

    # Handle www.youtube.com or m.youtube.com links
    if 'youtube.com' in parsed.netloc:
        query = parse_qs(parsed.query)
        video_id = query.get('v', [None])[0]
        if video_id:
            embed_url = _build_embed_url(video_id)
            if embed_url:
                return embed_url

        # Handle already embedded URLs or /shorts/, /live/ formats
        path_match = re.search(r'/(embed|shorts|live)/([\w-]+)', parsed.path)
        if path_match:
            embed_url = _build_embed_url(path_match.group(2))
            if embed_url:
                return embed_url

    # Fallback to original value so the iframe still loads something if possible
    return value
