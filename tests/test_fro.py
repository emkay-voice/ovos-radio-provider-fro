"""Radio FRO's page: times, titles, and who makes a programme."""
import json
import datetime
from zoneinfo import ZoneInfo

import pytest
from ovos_radio_provider_fro import ROOM, FROProvider, read_day
from ovos_media_provider_radio.provider import fits

LANGS = ["ca-ES", "da-DK", "de-DE", "en-US", "es-ES", "eu-ES", "fr-FR", "gl-ES", "it-IT", "nb-NO", "nl-NL", "pt-BR", "pt-PT", "sv-SE"]


def at(zone, *when):
    return int(datetime.datetime(*when, tzinfo=ZoneInfo(zone)).timestamp())


def article(clock, title, text="", maker=""):
    maker = f'<div class="producer">ProduzentIn: {maker}</div>' if maker else ""
    return f'''<article class="program accordion-item program-1"><div class="program-date">
        {clock} <div class="x"></div></div><h2 class="program-title" id="t"> {title} </h2>
        <div class="program-content accordion-body"><div class="series-category"><span style="x"> Musik </span></div> {text}
        <aside class="program-meta">{maker}</aside></div></article>'''


PAGE = article("0.00 - 6.00", "FROmat", "ausgew&auml;hlte Musik", "Musikredaktion") + article("6.00 - 7.30", "Kunst &amp; Kultur", "Ein Satz. " * 60, "Anna") + \
    article("22.00 - 24.00", "Nachts")


def test_a_day():
    first, second, last = read_day(PAGE, datetime.date(2026, 12, 30))
    assert (first.title, first.about) == ("FROmat", "ausgewählte Musik (Musikredaktion)")
    assert (first.start, first.end) == (at("Europe/Vienna", 2026, 12, 30), at("Europe/Vienna", 2026, 12, 30, 6))
    assert second.title == "Kunst & Kultur" and len(second.about) <= ROOM and second.about.endswith("Ein Satz. (Anna)")
    assert (last.about, last.end) == ("", at("Europe/Vienna", 2026, 12, 31))
    with pytest.raises(ValueError):
        read_day("<html></html>", datetime.date(2026, 12, 30))


def test_the_days_asked_for():
    p, asked = FROProvider(), []
    p.get = lambda address: asked.append(address[-10:]) or PAGE
    start = at("Europe/Copenhagen", 2026, 12, 30)
    assert len(p.programmes(start, start + 86400, ["fro"])["fro"]) == 3 and asked == ["2026-12-30"]


def test_it_is_off_until_its_terms_are_read():
    assert sorted(FROProvider.terms) == LANGS and all("fro.at" in t for t in FROProvider.terms.values())


def test_its_stations_can_be_used():
    stations = FROProvider().stations("da-DK", "DK")
    assert stations and all(not fits(s) and s.url.startswith("https://") and s.site.startswith("https://") for s in stations)
    assert any(s.main for s in stations) and FROProvider.browser is False


def test_recordings():
    item = ('<item><title><![CDATA[{0} &#8211; x]]></title><dc:creator>Ann</dc:creator><cba:broadcastDate>Wed, {1} Dec 2026 18:00:00</cba:broadcastDate>'
            '<enclosure url="https://cba.media/{0}.mp3" length="1" type="audio/mpeg" /></item>')
    series = [{"title": {"rendered": "FROzine"}, "modified": m, "slug": s, "post_parent": p} for m, s, p in (
        ("2025", "frozine-2", 262315), ("2026", "frozine", 262315), ("2027", "another", 1))]
    asked = []
    p = FROProvider()
    p.get = lambda address: asked.append(address) or (json.dumps(series) if "/series?" in address else item.format("a", 22) + item.format("b", 23))
    found = p.recordings("frozine", "de-DE")
    assert [(f.title, str(f.day), f.url) for f in found] == [("b – x (Ann)", "2026-12-23", "https://cba.media/b.mp3"), ("a – x (Ann)", "2026-12-22", "https://cba.media/a.mp3")]
    assert asked[-1] == "https://cba.media/podcast/frozine/feed" and found[0].start == 1798045200
    assert p.recordings("genstart", "da-DK") == []
