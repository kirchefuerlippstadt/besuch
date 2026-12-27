#!/usr/bin/env python3
"""Erzeugt kalender/JJJJ-MM-TT.ics für alle Sonntage bis Ende 2028.
Bei neuem Ort oder neuer Uhrzeit hier ändern, dazu TERMIN in index.html, und neu ausführen."""
from datetime import date, datetime, time, timedelta
from pathlib import Path

ORT = 'JUPP, Görresstraße 2, 59557 Lippstadt'
TITEL = 'Gottesdienst – Kirche für Lippstadt'
INFO = ('Einlass ab 10:45 Uhr, Beginn um 11 Uhr. Gegen 12:15 Uhr öffnet das Café. '
        'Wir sind im 2. Obergeschoss, leider ohne Aufzug. '
        'Parken kannst du an der Josefkirchstraße neben der St. Josef Kirche.')
# Ortszeit statt UTC, sonst zeigt das iPhone zusätzlich eine GMT-Zeile
ZEITZONE = ['BEGIN:VTIMEZONE', 'TZID:Europe/Berlin',
            'BEGIN:DAYLIGHT', 'DTSTART:19810329T020000', 'RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU',
            'TZOFFSETFROM:+0100', 'TZOFFSETTO:+0200', 'TZNAME:CEST', 'END:DAYLIGHT',
            'BEGIN:STANDARD', 'DTSTART:19961027T030000', 'RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU',
            'TZOFFSETFROM:+0200', 'TZOFFSETTO:+0100', 'TZNAME:CET', 'END:STANDARD', 'END:VTIMEZONE']
BEGINN, ENDE = time(10, 45), time(12, 15)
VON, BIS = date(2026, 12, 27), date(2028, 12, 31)


def esc(s):
    return s.replace('\\', '\\\\').replace(',', '\\,').replace(';', '\\;')


def falten(zeile):
    """Zeilen auf höchstens 75 Byte umbrechen (RFC 5545)."""
    teile, akt = [], ''
    for z in zeile:
        if len((akt + z).encode()) > 74:
            teile.append(akt)
            akt = ''
        akt += z
    return '\r\n '.join(teile + [akt])


def lokal(tag, uhr):
    return datetime.combine(tag, uhr).strftime('%Y%m%dT%H%M%S')


ziel = Path(__file__).parent / 'kalender'
ziel.mkdir(exist_ok=True)
tag = VON
while tag <= BIS:
    zeilen = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Kirche für Lippstadt//Besuch//DE',
              *ZEITZONE, 'BEGIN:VEVENT', f'UID:{tag}@besuch.kirchefuerlippstadt.de', 'DTSTAMP:20261227T000000Z',
              f'DTSTART;TZID=Europe/Berlin:{lokal(tag, BEGINN)}',
              f'DTEND;TZID=Europe/Berlin:{lokal(tag, ENDE)}', f'SUMMARY:{esc(TITEL)}',
              f'LOCATION:{esc(ORT)}', f'DESCRIPTION:{esc(INFO)}',
              'END:VEVENT', 'END:VCALENDAR']
    (ziel / f'{tag}.ics').write_bytes(('\r\n'.join(map(falten, zeilen)) + '\r\n').encode())
    tag += timedelta(days=7)
