"""Netflix logged-out page seasons completed with TMDB dates and later episodes.

The public page embeds every season but at most ten episodes per season, without
dates. TMDB fills only seasons whose numbering agrees with the page. Nothing is
guessed: an episode list that stays incomplete is rejected as a whole.
"""

import json
import re
from datetime import date, timedelta

from ..setup import P
from .export_normalizer import normalize_date, normalize_thumb


MAX_CANDIDATES = 5
_JS_ESCAPE = re.compile(r'\\(x[0-9a-fA-F]{2}|.)', re.S)
_HANGUL = re.compile('[가-힣]')


def _report(reason, **counts):
    try:
        # Reasons, season numbers and counts only; no titles, URLs or responses.
        detail = ''.join(f' {key}={value}' for key, value in counts.items())
        P.logger.info(f'NETFLIX_PUBLIC reason={reason}{detail}')
    except Exception:
        pass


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


def _plausible_count(season, count):
    """Check a TMDB count for a season whose page neither lists nor states its size.

    Without this, a show that TMDB splits differently (parts merged into one
    season) would gain another season's episodes.
    """
    if season['declared']:
        return count == season['declared']
    estimate = season['estimate']
    return estimate is not None and abs(count - estimate) <= max(1, estimate * 0.1)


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


def _data(response):
    return response['data'] if isinstance(response, dict) and response.get('ret') == 'success' else None


def _season_fits(season, count):
    known = len(season['episodes'])
    if season['complete']:
        return count >= known
    if season['declared']:
        return count >= season['declared'] > known
    return count > known and season['estimate'] is not None


def find_tmdb_show(show, client):
    """Exact title, matching year and season sizes; a tie is not a match."""
    best, best_score = None, (0, 0)
    tied = False
    for item in (_data(client.search(show['title'])) or [])[:MAX_CANDIDATES]:
        if item['score'] < 95:  # SiteTmdbFtv gives 95+ only to equal titles.
            continue
        info = _data(client.info(item['code']))
        if not info:
            continue
        counts, years = {}, set()
        for season in info.get('seasons') or []:
            counts[season['season_no']] = season['epi_count']
            if re.match(r'\d{4}-', season.get('premiered') or ''):
                years.add(int(season['premiered'][:4]))
        # Release years can differ by one across time zones and split seasons.
        if isinstance(show['year'], int) and not any(abs(show['year'] - year) <= 1 for year in years):
            continue
        fits = [season for season in show['seasons'] if _season_fits(season, counts.get(season['index'], 0))]
        exact = [season for season in fits if (
            counts[season['index']] == len(season['episodes']) if season['complete']
            else _plausible_count(season, counts[season['index']]))]
        score = (len(fits), len(exact))
        if score > best_score:
            best, best_score, tied = (item['code'], info, counts), score, False
        elif fits and score == best_score:
            tied = True
    return None if tied else best


def _day(episode):
    try:
        return normalize_date(episode.get('premiered'))
    except ValueError:
        return None


def _thumb(episode):
    try:
        return normalize_thumb(episode.get('art'))
    except ValueError:
        return None


def merge_tmdb_season(season, rows, closed, today):
    """Fill one season in place; return False, unchanged, if numbering disagrees."""
    count = len(rows)
    if sorted(rows) != list(range(1, count + 1)):
        return False
    days = [_day(rows[number]) for number in range(1, count + 1)]
    known = len(season['episodes'])
    if season['complete']:
        released = known
    elif season['declared']:
        released = season['declared']
    else:
        released = sum(1 for day in days if day and day <= today.isoformat())
    if released < known or released > count:
        return False
    if not season['complete'] and (released == known or not _plausible_count(season, released)):
        return False
    # Extra TMDB episodes are acceptable only while the season is still airing.
    # One day of slack covers a release that the page does not list yet.
    recent = (today - timedelta(days=1)).isoformat()
    if released < count and (closed or any(day and day < recent for day in days[released:])):
        return False
    episodes = season['episodes']
    for number in range(known + 1, released + 1):
        episodes.append({'index': number, 'title': '', 'summary': '', 'thumbs': ''})
    for episode, day in zip(episodes, days):
        row = rows[episode['index']]
        if day:
            episode['originally_available_at'] = day
        # Untranslated TMDB text is left out rather than passed off as Korean.
        if not episode['title'] and row.get('is_title_kor'):
            episode['title'] = _text(row.get('title'))
        if not episode['summary'] and _HANGUL.search(_text(row.get('plot'))):
            episode['summary'] = _text(row.get('plot'))
        if not episode['thumbs']:
            episode['thumbs'] = _thumb(row) or ''
    season['complete'] = True
    if closed and released == count:
        episodes[-1]['is_finale'] = True
    return True


def apply_tmdb(show, client, today):
    match = find_tmdb_show(show, client)
    if match is None:
        _report('TMDB_NO_MATCH')
        return
    code, info, counts = match
    ended = info.get('status') in ('Ended', 'Canceled')
    last = max(season['index'] for season in show['seasons'])
    for season in show['seasons']:
        index = season['index']
        merged = False
        if _season_fits(season, counts.get(index, 0)):
            data = _data(client.info_season(f'{code}_{index}'))
            merged = bool(data) and merge_tmdb_season(season, data['episodes'], ended or index < last, today)
        if not merged:
            _report('TMDB_SEASON_MISMATCH', season=index)


def build_netflix_seasons(page_html, title_id, client=None, today=None):
    """Return title/summary/seasons, or None when any episode list is incomplete."""
    try:
        show = parse_netflix_page(page_html, title_id)
    except Exception:
        _report('PAGE_UNREADABLE')
        return None
    try:
        if client is None:
            from support_site import SiteTmdbFtv as client
        apply_tmdb(show, client, today or date.today())
    except Exception:
        _report('TMDB_UNAVAILABLE')
    missing = [str(season['index']) for season in show['seasons'] if not season['complete']]
    if missing:
        _report('EPISODES_INCOMPLETE', seasons=','.join(missing))
        return None
    episodes = [episode for season in show['seasons'] for episode in season['episodes']]
    _report('OK', episodes=len(episodes),
            undated=sum(1 for episode in episodes if not episode.get('originally_available_at')))
    return {'title': show['title'], 'summary': show['summary'], 'seasons': [
        {'index': season['index'], 'title': season['title'], 'summary': '', 'episodes': season['episodes']}
        for season in show['seasons']]}
