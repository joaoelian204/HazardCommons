"""Lectura de enlaces y títulos de informes de la SNGR: extrae número, territorio y periodo, y detecta inconsistencias.

Las reglas son heurísticas sobre el texto publicado y se aplican igual a todos los informes. Con dos fechas se lee el
periodo; con una sola, se toma como fecha de corte (fin del periodo) sin inventar el inicio. Lo que no se reconoce queda
nulo con su marca de calidad, nunca se adivina.
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from datetime import date
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

from hazardcommons_core.domain import DocumentQualityFlag

DOCUMENT_EXTENSIONS = frozenset({"pdf", "xlsx", "xls", "docx", "csv"})
REPORT_TITLE = re.compile(r"^(informe de situaci[oó]n|sitrep|infograf[ií]a)\b", re.IGNORECASE)
TYPE_AND_SCOPE = re.compile(
    r"^(?:informe de situaci[oó]n|sitrep|infograf[ií]a)\s*(?P<scope>.*?)\s*No\.?\s*\d+", re.IGNORECASE
)
REPORT_NUMBER = re.compile(r"No\.?\s*(?P<number>\d+)", re.IGNORECASE)
TERRITORY_AFTER_NUMBER = re.compile(
    r"No\.?\s*\d+\s*(?P<territory>[^–\-\d][^–]*?)\s*[–-]+\s*(?:desde|\d)", re.IGNORECASE
)
DAY_MONTH_YEAR = re.compile(r"(\d{2})/(\d{2})/(\d{4})")
FILE_NUMBER = re.compile(r"No-?(?P<number>\d+)", re.IGNORECASE)
NATIONAL_SCOPE = "nacional"
MINIMUM_TOKEN_LENGTH = 4


@dataclass(frozen=True, slots=True)
class DocumentLink:
    url: str
    label: str


@dataclass(frozen=True, slots=True)
class ParsedTitle:
    report_number: int | None
    territory: str | None
    period_start: date | None
    period_end: date | None


class _AnchorCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[DocumentLink] = []
        self._href: str | None = None
        self._text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "a":
            self._href = dict(attrs).get("href")
            self._text = []

    def handle_data(self, data: str) -> None:
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._href is not None:
            label = re.sub(r"\s+", " ", "".join(self._text)).strip()
            self.links.append(DocumentLink(self._href, label))
            self._href = None


def document_format(url: str) -> str | None:
    extension = urlsplit(url).path.rsplit(".", 1)[-1].lower()
    return extension if extension in DOCUMENT_EXTENSIONS else None


def report_links(html: str) -> list[DocumentLink]:
    collector = _AnchorCollector()
    collector.feed(html)
    return [link for link in collector.links if document_format(link.url) and REPORT_TITLE.match(link.label)]


def slug(text: str) -> str:
    without_accents = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", without_accents.lower()).strip("-")


def parse_title(label: str) -> ParsedTitle:
    number = REPORT_NUMBER.search(label)
    territory_match = TERRITORY_AFTER_NUMBER.search(label)
    scope_match = TYPE_AND_SCOPE.search(label)
    territory = (territory_match and territory_match["territory"].strip(" –-")) or (
        scope_match and scope_match["scope"].strip(" –-")
    )
    days = [date(int(year), int(month), int(day)) for day, month, year in DAY_MONTH_YEAR.findall(label)]
    return ParsedTitle(
        report_number=int(number["number"]) if number else None,
        territory=territory or None,
        period_start=days[0] if len(days) >= 2 else None,
        period_end=days[1] if len(days) >= 2 else (days[0] if days else None),
    )


def quality_flags(
    link: DocumentLink, title: ParsedTitle, links_per_url: Counter[str]
) -> tuple[DocumentQualityFlag, ...]:
    flags: list[DocumentQualityFlag] = []
    file_name = slug(unquote(urlsplit(link.url).path.rsplit("/", 1)[-1]))
    if links_per_url[link.url] > 1:
        flags.append(DocumentQualityFlag.SHARED_DOCUMENT)
    file_number = FILE_NUMBER.search(file_name)
    if title.report_number is not None and file_number and int(file_number["number"]) != title.report_number:
        flags.append(DocumentQualityFlag.NUMBER_MISMATCH)
    territory_tokens = [token for token in slug(title.territory or "").split("-") if len(token) >= MINIMUM_TOKEN_LENGTH]
    is_national = slug(title.territory or "").startswith(NATIONAL_SCOPE)
    if territory_tokens and not is_national and not any(token in file_name for token in territory_tokens):
        flags.append(DocumentQualityFlag.TERRITORY_MISMATCH)
    if title.period_end is None:
        flags.append(DocumentQualityFlag.PERIOD_NOT_PARSED)
    return tuple(flags)
