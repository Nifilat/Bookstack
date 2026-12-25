"""Reads book details from Open Library (https://openlibrary.org/developers/api)."""

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request

BASE_URL = 'https://openlibrary.org'
SECONDS_BETWEEN_REQUESTS = 1  # Open Library's limit for anonymous clients
FIELDS = 'key,cover_i,ratings_average,readinglog_count,number_of_pages_median'
BATCH = 50

SOURCE_NOTES = re.compile(
    r'''\\?\[\d+\\?\]|\(?Source: \w+\)|\[from Amazon\]|\s*-+\s*(?:Publisher|Wikipedia)\.?(?=\s|$)'''
    r'''|\s*-+\s*From publisher description\.?|This description comes from the publisher\.?'''
    r'''|\(?From the Trade Paperback edition\.?\)?|^From (?:wikipedia|inside front cover):\s*''',
    re.IGNORECASE,
)

COMMON_ENGLISH = {'the', 'and', 'of', 'a', 'to', 'in', 'is', 'his', 'her', 'with', 'for', 'that', 'by', 'an', 'as'}


class OpenLibrary:
    def __init__(self):
        self._last_request = 0

    def _get(self, path, params=None, attempts=3):
        url = f'{BASE_URL}{path}' + (f'?{urllib.parse.urlencode(params)}' if params else '')
        request = urllib.request.Request(url, headers={'User-Agent': 'book-importer/1.0'})
        for attempt in range(1, attempts + 1):
            time.sleep(max(0, self._last_request + SECONDS_BETWEEN_REQUESTS - time.monotonic()))
            self._last_request = time.monotonic()
            try:
                with urllib.request.urlopen(request, timeout=30) as response:
                    return json.load(response)
            except (urllib.error.URLError, TimeoutError):
                if attempt == attempts:
                    raise
                time.sleep(5 * attempt)

    def details(self, work_ids):
        """Cover, rating, page count and reader count for each work, keyed by its id."""
        found = {}
        for start in range(0, len(work_ids), BATCH):
            keys = ' OR '.join(f'/works/{work_id}' for work_id in work_ids[start:start + BATCH])
            docs = self._get('/search.json', {'q': f'key:({keys})', 'limit': BATCH, 'fields': FIELDS})['docs']
            found.update({doc['key'].split('/')[-1]: doc for doc in docs})
        return found

    def description(self, work_id):
        value = self._get(f'/works/{work_id}.json').get('description') or ''
        return clean_description(value['value'] if isinstance(value, dict) else value)


def clean_description(text):
    """Drops the source notes, links and reading lists that contributors add after the summary."""
    text = text.replace('\r\n', '\n')
    text = re.split(r'\n\s*-{3,}|\n\s*\*{3,}|\(\[source\]|\n\s*\[\d+\]:|\n\s*(?:Also )?[Cc]ontain(?:s|ed in)\b|\n\s*Source:', text)[0]
    text = re.sub(r'\[([^\]]+)\]\([^)]*\)|\[([^\]]+)\]\[\d+\]', lambda m: m[1] or m[2], text)
    text = re.sub(r'<[^>]+>|[*_]{1,3}(?=\S)|(?<=\S)[*_]{1,3}', '', text)
    text = SOURCE_NOTES.sub('', text)
    return re.sub(r'\n{3,}', '\n\n', text).strip()


def is_english(text):
    words = re.findall(r"[^\W\d_]+", text.lower())
    return bool(words) and sum(word in COMMON_ENGLISH for word in words) / len(words) > 0.12
