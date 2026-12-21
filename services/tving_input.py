"""Verify public Tving identities: episode inputs, sibling seasons and endings."""

import copy
import json
import re
from collections import Counter
from html.parser import HTMLParser

from .export_normalizer import normalize_date
from ..setup import P


class _NextData(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.active = False
        self.count = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == 'script' and dict(attrs).get('id') == '__NEXT_DATA__':
            self.active = True
            self.count += 1

    def handle_endtag(self, tag):
        if tag == 'script':
            self.active = False

    def handle_data(self, data):
        if self.active:
            self.parts.append(data)


def _report(reason):
    try:
        P.logger.info('TVING_INPUT_DIAG reason=%s', reason)
    except Exception:
        pass


def _raw_code(code):
    if isinstance(code, str) and code.startswith('KV'):
        return code[2:]
    return code


def _fetch_content_props(code, http_get=None):
    """One bounded public request; callers must validate the returned identity."""
    if http_get is None:
        import requests
        http_get = requests.get
    response = http_get('https://www.tving.com/contents/' + code,
                        headers={'User-Agent': 'Mozilla/5.0'}, timeout=(5, 15),
                        allow_redirects=False)
    try:
        if response.status_code != 200:
            raise ValueError('HTTP failed')
        page = response.text
        if not isinstance(page, str) or len(page) > 5_000_000:
            raise ValueError('invalid page')
        parser = _NextData()
        parser.feed(page)
        if parser.count != 1 or parser.active:
            raise ValueError('invalid next data')
        return json.loads(''.join(parser.parts))['props']['pageProps']
    finally:
        response.close()


def _season_index(value):
    if type(value) is int:
        return value if value >= 0 else None
    if type(value) is str and re.fullmatch(r'[0-9]{1,6}', value.strip()):
        return int(value)
    return None


def _episode_codes(season):
    """First and last E codes; the site names each episode image after its episode."""
    found = []
    for episode in season['episodes']:
        text = episode.get('code') or episode.get('thumbs')
        match = re.search(r'(?:^(?:KV)?|/)(E[0-9]{9})(?:\.[a-z]+)?(?:[/?].*)?$', text) if isinstance(text, str) else None
        if match:
            found.append((match[1], episode.get('index')))
    return found if len(found) < 2 else [found[0], found[-1]]


def _identify_season(season, requested, http_get):
    """Return the page info of the program this local season belongs to, or None.

    The page must name the same episode, the same number and the same series
    group (season_code) as the requested program.
    """
    number = _season_index(season['index'])
    codes = _episode_codes(season)
    for code, index in codes:
        try:
            info = _fetch_content_props(code, http_get)['contentInfo']
        except Exception:
            continue
        if (info.get('code') == code and re.fullmatch(r'P[0-9]+', str(info.get('program_code')))
                and info.get('season_code') and info['season_code'] == requested.get('season_code')
                and _season_index(info.get('season_no')) == number
                and _season_index(info.get('frequency')) == _season_index(index)):
            return info
        return None  # A conflicting page is an answer, not a reason to try again.
    if not codes and _season_index(requested.get('season_no')) == number:
        return requested
    return None


def combine_tving_seasons(program_id, show_data, enrich, http_get=None):
    """Complete every season of a series; each Tving season is its own program.

    `enrich(program_id, show, verified_season_index=n)` adds dates to one season.
    Returns None, for the plain per-program path, when the seasons cannot be
    identified. `unverified_seasons` and `excluded_seasons` are for the result
    message and are removed at export.
    """
    try:
        if (not isinstance(program_id, str) or not re.fullmatch(r'P[0-9]+', program_id)
                or not isinstance(show_data, dict) or _raw_code(show_data.get('code')) != program_id):
            return None
        seasons = show_data.get('seasons')
        if not isinstance(seasons, list) or len(seasons) < 2:
            return None
        for season in seasons:
            if (not isinstance(season, dict) or _season_index(season.get('index')) is None
                    or not isinstance(season.get('episodes'), list)
                    or any(not isinstance(ep, dict) for ep in season['episodes'])):
                _report('SEASONS_INVALID_LOCAL_SHAPE')
                return None
        requested = _fetch_content_props(program_id, http_get)['contentInfo']
        if requested.get('program_code') != program_id:
            _report('SEASONS_PROGRAM_MISMATCH')
            return None
        rows = [(season, _identify_season(season, requested, http_get))
                for season in sorted(copy.deepcopy(seasons), key=lambda item: _season_index(item['index']))]
        # A special can share a season number with the series; its category differs.
        # The category with the most episodes is the series.
        categories = Counter()
        for season, info in rows:
            if info:
                categories[info.get('category_code')] += len(season['episodes'])
        if not categories:
            _report('SEASONS_NOT_IDENTIFIED')
            return None
        category = categories.most_common(1)[0][0]
        chosen = {}
        for row in rows:
            season, info = row
            rank = (info is not None, info is not None and info.get('category_code') == category,
                    len(season['episodes']))
            number = _season_index(season['index'])
            if number not in chosen or rank > chosen[number][0]:
                chosen[number] = (rank, row)
        kept = [row for _, row in chosen.values()]
        dropped = [row for row in rows if not any(row is item for item in kept)]
        alone = [row for row in dropped if row[1] and row[1]['program_code'] == program_id]
        if alone:  # The input names the special itself.
            kept, dropped = alone[:1], []
        result = copy.deepcopy(show_data)
        result['seasons'], unverified = [], []
        for season, info in kept:
            number = _season_index(season['index'])
            if info is None:
                unverified.append(number)
            else:
                code = info['program_code']
                part = enrich(code, {'code': 'KV' + code, 'seasons': [season]}, verified_season_index=number)
                season = part['seasons'][0]
                _flag_finale(season['episodes'], info)
                if number == 1 or alone:
                    result['title'] = _title(info) or result.get('title')
            result['seasons'].append(season)
        if unverified:
            result['unverified_seasons'] = unverified
        if dropped:
            result['excluded_seasons'] = [_title(info or {}) or f"시즌 {season['index']}" for season, info in dropped]
        _report('SEASONS_COMBINED')
        return result
    except Exception:
        _report('SEASONS_LOOKUP_FAILED')
        return None


def _title(info):
    title = info.get('title')
    return title.strip() if isinstance(title, str) else ''


def _flag_finale(episodes, info):
    """Flag the last episode only when the program ended on its broadcast date."""
    try:
        last = max(episodes, key=lambda episode: _season_index(episode['index']))
        day = normalize_date(last.get('originally_available_at'))
        if day and info.get('broad_state') == 'CPBS0300' and str(info.get('broad_end_dt')) == day.replace('-', ''):
            last['is_finale'] = True
            return True
    except Exception:
        pass
    return False


def mark_tving_finale(program_id, show_data, http_get=None):
    """Return a copy with the finale flagged, for a show with one program season."""
    try:
        if (not isinstance(program_id, str) or not re.fullmatch(r'P[0-9]+', program_id)
                or not isinstance(show_data, dict) or _raw_code(show_data.get('code')) != program_id):
            return show_data
        seasons = show_data.get('seasons')
        if (not isinstance(seasons, list) or len(seasons) != 1 or not any(
                episode.get('originally_available_at') for episode in seasons[0]['episodes'])):
            return show_data
        info = _fetch_content_props(program_id, http_get)['contentInfo']
        result = copy.deepcopy(show_data)
        if info.get('program_code') == program_id and _flag_finale(result['seasons'][0]['episodes'], info):
            return result
        _report('FINALE_NOT_CONFIRMED')
    except Exception:
        _report('FINALE_LOOKUP_FAILED')
    return show_data


def resolve_tving_enrichment_input(site_code, show_data, http_get=None):
    """Return (program ID, show copy), or (None, original) on E-resolution failure.

    The legacy fetch keeps the original input. Only its verified E-bound show
    code is rebound to P for enrichment; conflicting identities are never fixed
    by guessing. P inputs do not make an additional HTTP request.
    """
    if not isinstance(site_code, str) or not site_code.startswith('E'):
        return site_code, show_data
    try:
        if not re.fullmatch(r'E[0-9]+', site_code) or not isinstance(show_data, dict):
            raise ValueError('invalid input')
        props = _fetch_content_props(site_code, http_get)
        info = props['contentInfo']
        program = info['program_code']
        if (info.get('code') != site_code or not isinstance(program, str)
                or not re.fullmatch(r'P[0-9]+', program)):
            raise ValueError('identity mismatch')
        if props.get('programCode') not in (None, '', program):
            raise ValueError('conflicting page identity')
        # A legacy show may retain KVE... (the original user input). Leaving
        # that unchanged makes the existing P-bound guard reject the resolution.
        local_code = _raw_code(show_data.get('code'))
        if local_code not in (None, '', site_code, program):
            _report('LOCAL_PROGRAM_CONFLICT')
            return None, show_data
        result = copy.deepcopy(show_data)
        result['code'] = 'KV' + program
        _report('EPISODE_RESOLVED')
        return program, result
    except Exception:
        # Do not log raw HTML, URLs, response objects or exception text.
        _report('EPISODE_RESOLUTION_FAILED')
        return None, show_data
