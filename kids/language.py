"""Single-language episode scheduling and strict language checks."""
import datetime,re,unicodedata
LANGUAGES=('ta','en')
# First new daily episode: Tamil on 28 Dec 2026 IST, then alternate calendar days.
START=datetime.date(2026,12,28)
def language_for_day(key):
    date=datetime.date.fromisoformat(key.removeprefix('day-').removesuffix('-extra'))
    return LANGUAGES[(date-START).days%2]
def check_language_text(text,language):
    if not isinstance(text,str) or not text.strip() or language not in LANGUAGES:
        raise ValueError('Missing selected-language text')
    text=unicodedata.normalize('NFC',text)
    def latin(c):return c.isascii() and c.isalpha()
    def tamil(c):return '\u0b80'<=c<='\u0bff'
    is_expected=tamil if language=='ta' else latin
    if not any(is_expected(c) and c.isalpha() for c in text):raise ValueError('Selected language absent')
    if any(unicodedata.category(c)[0] in ('L','M') and not is_expected(c) for c in text):
        raise ValueError('Other-language text detected')
    if re.search(r'[<>\[\]{}\\\n\r]',text) or 'http' in text.lower():raise ValueError('Unsafe text')
    return text
def choose_weekly(history):
    """Choose five unused sources, all having the same recorded language."""
    used={key for compilation in history['compilations'] for key in compilation['episode_keys']}
    grouped={lang:sorted((e for e in history['episodes'] if e.get('language')==lang and e['key'] not in used and not e.get('archive_pruned')),key=lambda e:(e['date'],e['key'])) for lang in LANGUAGES}
    ready=[(lang,group[:5]) for lang,group in grouped.items() if len(group)>=5]
    return min(ready,key=lambda x:(x[1][0]['date'],x[0])) if ready else None
