# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Radio FRO for ovos-media-provider-radio: the free radio of Linz in Austria, with its programmes, about a week
ahead, and recordings.

Radio FRO expressly welcomes the use of its site's own texts, with the source, the author and a link. So who makes a programme
is said with it. The recordings are on cba.media, the free radios' own archive, that has a podcast feed for each series and
invites podcast apps to use them. Off until the user has read the terms (`terms`).
"""
import datetime
import html
import json
import re
import time
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo

from ovos_broadcast_guide import sure
from ovos_media_provider_radio.provider import Programme, RadioProvider, Station, fetch

GUIDE = "https://www.fro.at/programm/?date={day}"
STREAM = "https://stream.fro.at/fro192.mp3"        # as on fro.at/livestream
ZONE = ZoneInfo("Europe/Vienna")
#: the archive: its series, which station each is from, and a series' feed
SERIES = "https://cba.media/wp-json/wp/v2/series?per_page=50&search={words}"
CBA_STATION = 262315
FEED = "https://cba.media/podcast/{slug}/feed"
#: says who is asking
AGENT = {"User-Agent": "ovos-radio-provider-fro (+https://github.com/emkay-voice/ovos-radio-provider-fro)"}
#: the skill keeps this many letters about a programme
ROOM = 300


def days(start, end):
    """The station's own days that touch the time from `start` to `end`."""
    day, last = (datetime.datetime.fromtimestamp(t, ZONE).date() for t in (start, end - 1))
    return [day + datetime.timedelta(days=i) for i in range((last - day).days + 1)]


def plain(markup):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", markup)).split())


def about(article):
    """The text about a programme, and who makes it; a long one ends at a whole sentence, or word."""
    body = re.search(r'class="program-content[^>]*>(.*?)(?:<aside|</article>|$)', article, re.S)
    text = plain(re.sub(r'<div class="series-category">.*?</div>', " ", body[1], flags=re.S)) if body else ""
    maker = re.search(r'<div class="producer">\s*ProduzentIn:(.*?)</div>', article, re.S)
    maker = f" ({plain(maker[1])})" if maker and plain(maker[1]) else ""
    room = ROOM - len(maker)
    if len(text) > room:
        cut = text[:room - 1]
        text = cut[:cut.rfind(". ") + 1] if ". " in cut[80:] else cut.rsplit(" ", 1)[0] + "…"
    return (text + maker[:ROOM]).strip()


def read_day(page, day):
    """[Programme] of one day's page."""
    def at(clock):
        hour, minute = (int(x) for x in clock.split("."))
        whole = datetime.datetime.combine(day + datetime.timedelta(days=hour // 24), datetime.time(hour % 24, minute), ZONE)
        return int(whole.timestamp())
    out = []
    for article in re.findall(r'<article class="program .*?</article>', page, re.S):
        clock = re.search(r'class="program-date">\s*(\d+\.\d\d)\s*-\s*(\d+\.\d\d)', article)
        title = re.search(r'<h2 class="program-title"[^>]*>(.*?)</h2>', article, re.S)
        if clock and title and plain(title[1]):
            start, end = at(clock[1]), at(clock[2])
            out.append(Programme(start, plain(title[1]), end if end > start else None, about(article)))
    if not out:
        raise ValueError("Radio FRO's page looks different than it did")
    return sorted(out, key=lambda p: p.start)


def read_feed(text):
    """The recordings in one of the archive's feeds, the newest first."""
    found = []
    for item in re.findall(r"<item>(.*?)</item>", text, re.S):
        url, title = re.search(r'<enclosure[^>]*url="([^"]+)"', item), re.search(r"<title>(.*?)</title>", item, re.S)
        sent = re.search(r"<cba:broadcastDate>\w+, (\d+ \w+ \d+ [\d:]+)", item)
        if url and title:
            sent = datetime.datetime.strptime(sent[1], "%d %b %Y %H:%M:%S").replace(tzinfo=ZONE) if sent else None
            title = plain(re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", title[1], flags=re.S))
            maker = re.search(r"<dc:creator>(.*?)</dc:creator>", item, re.S)
            found.append(Programme(int(sent.timestamp()) if sent else 0, title + (f" ({plain(maker[1])})" if maker else ""), url=html.unescape(url[1]),
                                   day=sent.date() if sent else None))
    return sorted(found, key=lambda p: -p.start)


class FROProvider(RadioProvider):
    name, title = "fro", "Radio FRO"
    why = "Radio FRO welcomes the use of its site's own texts, with the source, the author and a link."
    terms = json.loads((Path(__file__).parent / "terms.json").read_text(encoding="utf-8"))
    days = 1
    browser = False
    get = staticmethod(lambda address: fetch(address, **AGENT).decode("utf-8", "replace"))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._seen = {}

    def _once(self, key, make):
        """What a page says, read once an hour at most: a day here is part of two days there."""
        made, said = self._seen.get(key, (0, None))
        if time.time() - made > 3600:
            said = make()
            self._seen[key] = (time.time(), said)
        return said

    def stations(self, lang, country):
        return [Station("fro", "Radio FRO", "Radio FRO, Linz", STREAM, ["fro", "radio fro linz"], "https://www.fro.at")]

    def recordings(self, words, lang, day=None):
        series = [(sure(words, plain(s["title"]["rendered"])), s["modified"], s["slug"]) for s in json.loads(self.get(SERIES.format(words=quote(words))))
                  if s.get("post_parent") == CBA_STATION]
        alike, _, slug = max(series, default=(0, "", ""))
        return read_feed(self.get(FEED.format(slug=slug))) if alike >= 0.7 else []

    def programmes(self, start, end, stations):
        return {"fro": [p for day in days(start, end)
                        for p in self._once(day, lambda day=day: read_day(self.get(GUIDE.format(day=day)), day))]}
