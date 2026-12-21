"""Netflix logged-out page seasons completed with TMDB dates and later episodes.

The public page embeds every season but at most ten episodes per season, without
dates. TMDB fills only seasons whose numbering agrees with the page. Nothing is
guessed: an episode list that stays incomplete is rejected as a whole.
"""

import json
import re

from .tmdb_completion import complete_with_tmdb, report, report_result


LABEL = 'NETFLIX_PUBLIC'
_JS_ESCAPE = re.compile(r'\\(x[0-9a-fA-F]{2}|.)', re.S)


def _text(value):
    return value.strip() if isinstance(value, str) else ''


def _nodes(connection):
    return [edge['node'] for edge in connection['edges']]


def _estimate_count(node):
    """Season runtime over the mean listed runtime; None when either is absent."""
    total = node.get('totalDisplayRuntimeInSec')
    listed = [item.get('runtimeSec') for item in _nodes(node['episodes'])]
    if not isinstance(total, int) or not listed or not all(isinstance(value, int) and value > 0 for value in listed):
        return None
    return total * len(listed) / sum(listed)


def _find_show(value, title_id):
    """The page state nests the show under request-specific keys, so search it."""
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, dict):
            if str(item.get('videoId')) == title_id and isinstance(item.get('seasons'), dict):
                return item
            stack.extend(item.values())
        elif isinstance(item, list):
            stack.extend(item)
    return None


def parse_netflix_page(page_html, title_id):
    """Return the show with `complete`/`declared` season facts, or raise ValueError."""
    start = re.search(r'reactContext\s*=\s*(?=\{)', page_html)
    if not start:
        raise ValueError('missing page state')
    # The state is a JS literal: \xNN is valid there but not in JSON.
    script = page_html[start.end():].split('</script>', 1)[0]
    script = _JS_ESCAPE.sub(
        lambda match: '\\u00' + match[1][1:] if len(match[1]) == 3 else match[0], script)
    state, _ = json.JSONDecoder().raw_decode(script)
    show = _find_show(state, title_id)
    if show is None or not _text(show.get('title')):
        raise ValueError('missing show')
    nodes = _nodes(show['seasons'])
    if not nodes or show['seasons']['pageInfo']['hasNextPage']:
        raise ValueError('season list incomplete')
    count = re.search(r'에피소드\s*(\d+)개', _text(show.get('numSeasonsLabel')))
    seasons = {}
    for node in nodes:
        number = re.search(r'\d+', _text(node.get('numberLabelV2')))
        if not number and len(nodes) > 1:
            raise ValueError('unknown season number')
        index = int(number[0]) if number else 1
        episodes = [{
            'index': item['number'],
            'title': _text(item.get('title')),
            'summary': _text(item.get('shortSynopsis')),
            'thumbs': _text((item.get('merchStill300') or {}).get('url')),
        } for item in _nodes(node['episodes'])]
        if index in seasons or [item['index'] for item in episodes] != list(range(1, len(episodes) + 1)):
            raise ValueError('unexpected numbering')
        if not episodes:
            continue  # Announced seasons have no episodes yet.
        seasons[index] = {
            'index': index,
            'title': _text(node.get('numberLabelV2')) if number else f'시즌 {index}',
            'episodes': episodes,
            'complete': not node['episodes']['pageInfo']['hasNextPage'],
            'declared': int(count[1]) if count and len(nodes) == 1 else None,
            'estimate': _estimate_count(node),
        }
    if not seasons:
        raise ValueError('no episodes')
    return {'title': _text(show['title']), 'summary': _text(show.get('shortSynopsis')),
            'year': show.get('latestYear'), 'seasons': [seasons[key] for key in sorted(seasons)]}


def build_netflix_seasons(page_html, title_id, client=None, today=None):
    """Return title/summary/seasons, or None when any episode list is incomplete."""
    try:
        show = parse_netflix_page(page_html, title_id)
    except Exception:
        report(LABEL, 'PAGE_UNREADABLE')
        return None
    complete_with_tmdb(show, LABEL, client, today)
    missing = [str(season['index']) for season in show['seasons'] if not season['complete']]
    if missing:
        report(LABEL, 'EPISODES_INCOMPLETE', seasons=','.join(missing))
        return None
    report_result(LABEL, show['seasons'])
    return {'title': show['title'], 'summary': show['summary'], 'seasons': [
        {'index': season['index'], 'title': season['title'], 'summary': '', 'episodes': season['episodes']}
        for season in show['seasons']]}
