"""Shared display-date convention and removal of legacy display decoration."""

import re
from datetime import datetime


KOREAN_WEEKDAYS = ['월', '화', '수', '목', '금', '토', '일']
_BROADCAST_PREFIX = re.compile(r'^\d{4}([.-])\d{1,2}\1\d{1,2}\.?\([월화수목금토일]\)\s*')
FINALE_MARKER = '[마지막회]'


def strip_broadcast_prefix(title):
    """Strip only the known leading date+Korean-weekday display syntax.

    This never supplies a date. Undecorated dates/numbers in real titles remain.
    Padded and unpadded month/day prefixes, with or without the dot after the day,
    are accepted, including repeated prefixes from older output, for idempotent export.
    """
    if title is None:
        return ''
    if not isinstance(title, str):
        raise ValueError('episode title must be a string')
    title = title.strip()
    while _BROADCAST_PREFIX.match(title):
        title = _BROADCAST_PREFIX.sub('', title, count=1).strip()
    return title


def format_korean_broadcast_date(date_text):
    """Daum episode convention (support_site); export passes a validated ISO date here."""
    if not date_text:
        return ''
    try:
        parsed = datetime.strptime(date_text[:10], '%Y-%m-%d')
        return f"{parsed.year:04d}.{parsed.month:02d}.{parsed.day:02d}.({KOREAN_WEEKDAYS[parsed.weekday()]})"
    except ValueError:
        return ''


def strip_display_decoration(title):
    """The provider's own title, for checks that must ignore Korean decoration."""
    title = strip_broadcast_prefix(title)
    return title[len(FINALE_MARKER):].strip() if title.startswith(FINALE_MARKER) else title


def format_episode_title(title, date_text, is_finale=False):
    title = strip_broadcast_prefix(title)
    if is_finale and not title.startswith(FINALE_MARKER):
        title = f'{FINALE_MARKER} {title}'.strip()
    prefix = format_korean_broadcast_date(date_text)
    return f'{prefix} {title}' if prefix and title else prefix or title
