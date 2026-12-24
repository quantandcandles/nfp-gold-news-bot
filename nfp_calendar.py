# nfp_calendar.py - read the official NFP (Employment Situation) dates from the BLS website

import re
import urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import config

NEW_YORK = ZoneInfo("America/New_York")
HEADERS = {
    "User-Agent": config.BLS_USER_AGENT,
    "Accept": "text/html,text/calendar;q=0.9,*/*;q=0.8",
}
MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], start=1)}


class CalendarError(Exception):
    pass


def download(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", "replace")


def dates_from_schedule_page(html):
    """The schedule table: 'December 2026 | Jan. 08, 2027 | 08:30 AM'."""
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"(&nbsp;|\s)+", " ", text)
    pattern = (r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(\d{1,2}),\s+(\d{4})"
               r"\s+(\d{1,2}):(\d{2})\s*([AP])\.?M")
    found = []
    for mon, day, year, hh, mm, ap in re.findall(pattern, text):
        hour = int(hh) % 12 + (12 if ap == "P" else 0)
        found.append(datetime(int(year), MONTHS[mon.lower()], int(day), hour, int(mm), tzinfo=NEW_YORK))
    return found


def dates_from_calendar_feed(ics):
    """The BLS calendar feed: events named 'Employment Situation' with their start time."""
    ics = re.sub(r"\r?\n[ \t]", "", ics)                 # join folded lines
    found = []
    for event in ics.split("BEGIN:VEVENT")[1:]:
        name = re.search(r"^SUMMARY[^:\n]*:(.*)$", event, re.M)
        start = re.search(r"^DTSTART[^:\n]*:(\d{8})T(\d{4})", event, re.M)
        if not name or not start:
            continue
        title = name.group(1).strip().lower()
        if not title.startswith("employment situation") or "veteran" in title:
            continue
        d, t = start.groups()
        found.append(datetime(int(d[:4]), int(d[4:6]), int(d[6:]), int(t[:2]), int(t[2:]), tzinfo=NEW_YORK))
    return found


def all_releases():
    """Every NFP release time BLS lists, from whichever sources answer."""
    releases, errors = set(), []
    for url in config.BLS_SOURCES:
        try:
            body = download(url)
            got = dates_from_calendar_feed(body) if url.endswith(".ics") else dates_from_schedule_page(body)
            if not got:
                raise CalendarError("no NFP dates found on the page")
            releases.update(got)
        except Exception as e:
            errors.append(f"{url} -> {e}")
    if not releases:
        raise CalendarError("could not read the BLS calendar: " + " | ".join(errors))
    return sorted(releases)


def next_release(now_utc=None, keep_hours=10):
    """The NFP release to work on (New York time): the next one, or today's if its
    trading day is still running (so a restarted bot picks up today's trades)."""
    now_utc = now_utc or datetime.now(timezone.utc)
    for release in all_releases():
        if release + timedelta(hours=keep_hours) > now_utc:
            return release
    raise CalendarError("BLS lists no NFP release after today")
