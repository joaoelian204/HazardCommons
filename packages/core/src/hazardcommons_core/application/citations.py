"""Caso de uso: citas de una release y de cada fuente usada, en texto y BibTeX.

Solo se usan metadatos verificados del registro de fuentes. Lo que falta se declara como pendiente,
nunca se completa con suposiciones. La fecha de consulta es la última recuperación real de cada fuente en la release (eventos y series).
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date
from typing import Any

from hazardcommons_core.domain.contracts import PHYSICAL_EVENTS, SERIES_OBSERVATIONS
from hazardcommons_core.domain.releases import ReleaseManifest
from hazardcommons_core.domain.sources import Source
from hazardcommons_core.kernel.registry import Registry
from hazardcommons_core.ports.catalog import SourceCatalog
from hazardcommons_core.ports.publishing import Publisher, ReleaseNotFoundError
from hazardcommons_core.ports.storage import TableStore

PROJECT_NAME = "HazardCommons"
PROJECT_AUTHORS = "HazardCommons contributors"
PROJECT_REPOSITORY = "https://github.com/joaoelian204/HazardCommons"


@dataclass(frozen=True, slots=True)
class Citation:
    key: str
    text: str
    bibtex: str
    pending_verification: tuple[str, ...] = ()


def _bibtex(entry_key: str, fields: Mapping[str, str]) -> str:
    body = ",\n".join(f"  {name} = {{{value}}}" for name, value in fields.items())
    return f"@misc{{{entry_key},\n{body}\n}}"


def release_citation(manifest: ReleaseManifest) -> Citation:
    year = manifest.created_at.year
    title = f"{PROJECT_NAME}, release {manifest.release}"
    return Citation(
        key=f"hazardcommons_{manifest.release}",
        text=(
            f"{PROJECT_AUTHORS} ({year}). {title} (esquema {manifest.schema_version}, "
            f"pipeline {manifest.pipeline_version}) [conjunto de datos derivado]. {PROJECT_REPOSITORY}"
        ),
        bibtex=_bibtex(
            f"hazardcommons_{manifest.release}".replace("-", "_"),
            {
                "author": f"{{{PROJECT_AUTHORS}}}",
                "title": title,
                "year": str(year),
                "howpublished": f"\\url{{{PROJECT_REPOSITORY}}}",
                "note": f"Esquema {manifest.schema_version}, pipeline {manifest.pipeline_version}",
            },
        ),
    )


def source_citation(source: Source, accessed_on: date) -> Citation:
    pending = []
    if not source.attribution_text:
        pending.append("texto de atribución exigido por la fuente")
    if not (source.license_id or source.terms_url):
        pending.append("licencia o términos de uso")
    author = source.attribution_text or source.institution_name
    pending_note = f" Pendiente de verificar: {'; '.join(pending)}." if pending else ""
    return Citation(
        key=source.source_id,
        text=(
            f"{author}. {source.dataset_name}. {source.official_landing_url} "
            f"(consultado el {accessed_on.isoformat()}).{pending_note}"
        ),
        bibtex=_bibtex(
            source.source_id.replace("-", "_"),
            {
                "author": f"{{{author}}}",
                "title": source.dataset_name,
                "howpublished": f"\\url{{{source.official_landing_url}}}",
                "note": f"Consultado el {accessed_on.isoformat()}.{pending_note}",
            },
        ),
        pending_verification=tuple(pending),
    )


def _last_retrieval_by_source(rows: Iterable[Mapping[str, Any]]) -> dict[str, date]:
    last_retrieval: dict[str, date] = {}
    for row in rows:
        retrieved_on = row["retrieved_at"].date()
        last_retrieval[row["source_id"]] = max(retrieved_on, last_retrieval.get(row["source_id"], retrieved_on))
    return last_retrieval


class CiteRelease:
    def __init__(self, registry: Registry) -> None:
        self._registry = registry

    def run(self, release: str | None = None) -> list[Citation]:
        publisher = self._registry.resolve(Publisher)
        manifest = publisher.manifest(release) if release else publisher.latest_manifest()
        if manifest is None:
            raise ReleaseNotFoundError("Aún no hay releases publicadas. Ejecuta `build`.")

        release_tables = publisher.release_tables(manifest.release)
        table_store = self._registry.resolve(TableStore)
        sourced_rows = (
            row
            for dataset_id in (PHYSICAL_EVENTS, SERIES_OBSERVATIONS)
            if dataset_id in release_tables
            for row in table_store.read(release_tables[dataset_id])
        )
        last_retrieval = _last_retrieval_by_source(sourced_rows)
        catalog = self._registry.resolve(SourceCatalog)
        return [
            release_citation(manifest),
            *(
                source_citation(catalog.get(source_id), accessed_on)
                for source_id, accessed_on in sorted(last_retrieval.items())
            ),
        ]
