"""Conector de la API REST pública de la SNGR (WordPress `wp-json/wp/v2/posts`): indexa cada informe de situación enlazado.

Pagina por publicaciones modificadas desde la fecha pedida. Cada enlace a un documento oficial se vuelve un registro
con su título original, número, territorio, periodo y marcas de calidad. Las cifras de impacto viven dentro de los PDF y
se extraen en otra etapa; aquí no se interpreta su contenido.
"""

from __future__ import annotations

import json
from collections import Counter
from collections.abc import Iterator, Mapping
from datetime import UTC, datetime, timedelta
from typing import Any

from hazardcommons_connector_sngr.territories import classify_territory
from hazardcommons_connector_sngr.titles import DocumentLink, document_format, parse_title, quality_flags, report_links
from hazardcommons_core.domain import (
    NormalizedEntity,
    Provenance,
    SituationReport,
    Source,
    SourceArtifact,
    SourceRecord,
    sha256_hex,
)
from hazardcommons_core.ports import Clock, FetchRequest, HttpClient, RunContext, SourceSchemaError

DEFAULT_LOOKBACK = timedelta(days=120)
PAGE_SIZE = 100
POST_FIELDS = "id,date_gmt,modified_gmt,link,title,content"


def _posts(content: bytes) -> list[Mapping[str, Any]]:
    try:
        posts = json.loads(content)
    except json.JSONDecodeError as error:
        raise SourceSchemaError(f"Respuesta de la SNGR no es JSON válido: {error}") from error
    if not isinstance(posts, list):
        raise SourceSchemaError("La API de la SNGR no devolvió una lista de publicaciones (¿cambió la API?).")
    return posts


def _utc(wordpress_gmt: str | None) -> datetime | None:
    return None if not wordpress_gmt else datetime.fromisoformat(wordpress_gmt).replace(tzinfo=UTC)


class SngrSituationReportsConnector:
    def __init__(self, source: Source, search_terms: tuple[str, ...]) -> None:
        if not source.access_url:
            raise SourceSchemaError(f"La fuente '{source.source_id}' no tiene access_url configurada.")
        self._source = source
        self._search_terms = search_terms

    @property
    def source(self) -> Source:
        return self._source

    def fetch(self, request: FetchRequest, http: HttpClient, clock: Clock) -> Iterator[SourceArtifact]:
        modified_since = request.start or clock.now() - DEFAULT_LOOKBACK
        for search_term in self._search_terms:
            page = 1
            while True:
                query_params = {
                    "search": search_term,
                    "modified_after": modified_since.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S"),
                    "per_page": str(PAGE_SIZE),
                    "page": str(page),
                    "orderby": "modified",
                    "_fields": POST_FIELDS,
                    **request.params,
                }
                response = http.get(self._source.access_url or "", params=query_params)
                yield SourceArtifact.from_bytes(
                    source_id=self._source.source_id,
                    url=response.url,
                    retrieved_at=clock.now(),
                    content=response.content,
                    media_type=response.media_type,
                    http_status=response.status,
                    request_params=query_params,
                )
                if len(_posts(response.content)) < PAGE_SIZE:
                    break
                page += 1

    def parse(self, artifact: SourceArtifact, run: RunContext) -> Iterator[SourceRecord]:
        for post in _posts(artifact.content):
            links = report_links(post.get("content", {}).get("rendered", ""))
            links_per_url = Counter(link.url for link in links)
            for link in links:
                document_id = sha256_hex(f"{post['id']}|{link.label}|{link.url}".encode())[:16]
                record_id = f"{post['id']}:{document_id}"
                yield SourceRecord(
                    source_record_key=f"{self._source.source_id}:{record_id}",
                    source_id=self._source.source_id,
                    source_record_id=record_id,
                    payload={
                        "document_id": document_id,
                        "label": link.label,
                        "url": link.url,
                        "shared_by": links_per_url[link.url],
                        "post_id": post["id"],
                        "post_title": post.get("title", {}).get("rendered"),
                        "post_link": post.get("link"),
                        "post_date_gmt": post.get("date_gmt"),
                        "post_modified_gmt": post.get("modified_gmt"),
                    },
                    provenance=Provenance(
                        source_id=self._source.source_id,
                        source_record_id=record_id,
                        retrieved_at=artifact.retrieved_at,
                        pipeline_version=run.pipeline_version,
                        schema_version=run.schema_version,
                        source_record_url=link.url,
                        source_dataset=self._source.dataset_name,
                        source_published_at=_utc(post.get("modified_gmt")),
                        source_file_sha256=artifact.sha256,
                        license_id=self._source.license_id,
                    ),
                )

    def normalize(self, record: SourceRecord) -> Iterator[NormalizedEntity]:
        payload = record.payload
        published_at = _utc(payload["post_date_gmt"])
        if published_at is None:
            raise SourceSchemaError(f"La publicación {payload['post_id']} de la SNGR no tiene fecha.")
        title = parse_title(payload["label"])
        province, territorial_scope = classify_territory(title.territory)
        links_per_url = Counter({payload["url"]: payload["shared_by"]})
        link = DocumentLink(payload["url"], payload["label"])
        yield SituationReport(
            document_id=payload["document_id"],
            title=payload["label"],
            document_url=payload["url"],
            document_format=document_format(payload["url"]) or "desconocido",
            published_at=published_at,
            territory=title.territory,
            province=province,
            territorial_scope=str(territorial_scope),
            report_number=title.report_number,
            period_start=title.period_start,
            period_end=title.period_end,
            collection_title=payload["post_title"],
            collection_url=payload["post_link"],
            modified_at=_utc(payload["post_modified_gmt"]),
            quality_flags=quality_flags(link, title, links_per_url),
        )
