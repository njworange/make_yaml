"""Complete a provider's public season list with TMDB dates and later episodes.

Shared by the collectors whose logged-out pages omit dates and may omit
episodes. Provider text always wins. Each season states what its page proves:
`complete` (every episode is listed), `declared`/`estimate` (the size of a
partly listed season) or `open` (the page cannot tell how many there are).
"""

import re
from datetime import date, timedelta

from ..setup import P
from .export_normalizer import normalize_date, normalize_thumb


MAX_CANDIDATES = 5
_HANGUL = re.compile('[가-힣]')


def report(label, reason, **counts):
    try:
        # Reasons, season numbers and counts only; no titles, URLs or responses.
        detail = ''.join(f' {key}={value}' for key, value in counts.items())
        P.logger.info(f'{label} reason={reason}{detail}')
    except Exception:
        pass


def _text(value):
    return value.strip() if isinstance(value, str) else ''


def _data(response):
    return response['data'] if isinstance(response, dict) and response.get('ret') == 'success' else None


def _plausible_count(season, count):
    """Check a TMDB count for a season whose page neither lists nor states its size.

    Without this, a show that TMDB splits differently (parts merged into one
    season) would gain another season's episodes.
    """
    if season['declared']:
        return count == season['declared']
    estimate = season['estimate']
    return estimate is not None and abs(count - estimate) <= max(1, estimate * 0.1)


def _season_fits(season, count):
    known = len(season['episodes'])
    if season['complete']:
        return count >= known
    if season.get('open'):
        return count >= max(known, 1)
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
            else not season.get('open') and _plausible_count(season, counts[season['index']]))]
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


def _korean_text(row):
    title = _text(row.get('title')) if row.get('is_title_kor') else ''
    summary = _text(row.get('plot'))
    return title, summary if _HANGUL.search(summary) else ''


def _korean(row):
    return any(_korean_text(row))


def merge_tmdb_season(season, rows, closed, today):
    """Fill one season in place; return False, unchanged, if numbering disagrees."""
    count = len(rows)
    if sorted(rows) != list(range(1, count + 1)):
        return False
    days = [_day(rows[number]) for number in range(1, count + 1)]
    known = len(season['episodes'])
    if [episode['index'] for episode in season['episodes']] != list(range(1, known + 1)):
        return False
    if season['complete']:
        released = known
    elif season['declared']:
        released = season['declared']
    else:
        released = sum(1 for day in days if day and day <= today.isoformat())
    if released < known or released > count:
        return False
    if season.get('open'):
        # A wholly unlisted season needs Korean text; dates alone are not metadata.
        if not released or not known and not any(_korean(rows[number]) for number in range(1, released + 1)):
            return False
    elif not season['complete'] and (released == known or not _plausible_count(season, released)):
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
        title, summary = _korean_text(row)
        if not episode['title']:
            episode['title'] = title
        if not episode['summary']:
            episode['summary'] = summary
        if not episode.get('thumbs'):
            episode['thumbs'] = _thumb(row) or ''
    season['complete'] = True
    if closed and released == count:
        episodes[-1]['is_finale'] = True
    return True


def _apply(show, client, today, label):
    match = find_tmdb_show(show, client)
    if match is None:
        report(label, 'TMDB_NO_MATCH')
        return
    code, info, counts = match
    ended = info.get('status') in ('Ended', 'Canceled')
    last = max(season['index'] for season in show['seasons'])
    consistent = True
    # Open seasons rely on the sizes of the others, so they are merged last.
    for season in sorted(show['seasons'], key=lambda item: bool(item.get('open'))):
        index = season['index']
        merged = False
        if _season_fits(season, counts.get(index, 0)) and (consistent or not season.get('open')):
            data = _data(client.info_season(f'{code}_{index}'))
            merged = bool(data) and merge_tmdb_season(season, data['episodes'], ended or index < last, today)
        if not merged:
            consistent = False
            report(label, 'TMDB_SEASON_MISMATCH', season=index)


def complete_with_tmdb(show, label, client=None, today=None):
    """Fill `show` in place. Any TMDB failure leaves the provider data as it was."""
    try:
        if client is None:
            from support_site import SiteTmdbFtv as client
        _apply(show, client, today or date.today(), label)
    except Exception:
        report(label, 'TMDB_UNAVAILABLE')


def report_result(label, seasons):
    episodes = [episode for season in seasons for episode in season['episodes']]
    report(label, 'OK', episodes=len(episodes),
           undated=sum(1 for episode in episodes if not episode.get('originally_available_at')))
