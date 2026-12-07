"""Contratos tabulares versionados: columnas, tipos lógicos, unidades y nulabilidad de cada dataset."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum

PHYSICAL_EVENTS = "physical-events"
MATCH_CANDIDATES = "event-match-candidates"
TRANSFORMATIONS = "transformations"
SOURCE_RECORD_CHANGES = "source-record-changes"
MATCH_REVIEWS = "match-reviews"
SERIES_OBSERVATIONS = "series-observations"
ENSO_PHASES = "enso-phases"
SITUATION_REPORTS = "situation-reports"
TERRITORIAL_UNITS = "territorial-units"
REPORTED_FIGURES = "reported-figures"
FIGURE_REVIEWS = "figure-reviews"
SCHEMA_VERSION = "0.1.0"


class LogicalType(StrEnum):
    STRING = "string"
    FLOAT = "float"
    INTEGER = "integer"
    TIMESTAMP_UTC = "timestamp_utc"
    DATE = "date"
    JSON = "json"


@dataclass(frozen=True, slots=True)
class ColumnSpec:
    name: str
    logical_type: LogicalType
    nullable: bool
    description: str
    unit: str | None = None


PHYSICAL_EVENT_COLUMNS: tuple[ColumnSpec, ...] = (
    ColumnSpec("event_id", LogicalType.STRING, False, "Identificador interno del evento"),
    ColumnSpec("hazard_taxonomy_code", LogicalType.STRING, False, "Código de taxonomía HazardCommons (provisional)"),
    ColumnSpec("hazard_type", LogicalType.STRING, False, "Tipo de evento tal como lo clasifica la fuente"),
    ColumnSpec("identity_status", LogicalType.STRING, False, "Estado de identidad del evento canónico"),
    ColumnSpec("event_start_utc", LogicalType.TIMESTAMP_UTC, False, "Inicio del evento en UTC"),
    ColumnSpec("event_end_utc", LogicalType.TIMESTAMP_UTC, True, "Fin del evento en UTC"),
    ColumnSpec("latitude", LogicalType.FLOAT, True, "Latitud WGS84", "degrees"),
    ColumnSpec("longitude", LogicalType.FLOAT, True, "Longitud WGS84", "degrees"),
    ColumnSpec("country_iso3", LogicalType.STRING, True, "País ISO 3166-1 alfa-3"),
    ColumnSpec("primary_metric_value", LogicalType.FLOAT, True, "Valor de la métrica principal de la amenaza"),
    ColumnSpec("primary_metric_status", LogicalType.STRING, False, "ValueStatus de la métrica principal"),
    ColumnSpec("primary_metric_unit", LogicalType.STRING, True, "Unidad o tipo de la métrica principal"),
    ColumnSpec("source_specific_attributes", LogicalType.JSON, False, "Campos propios de la fuente, sin descartar"),
    ColumnSpec("source_id", LogicalType.STRING, False, "Fuente registrada"),
    ColumnSpec("source_record_id", LogicalType.STRING, False, "Identificador original del proveedor"),
    ColumnSpec("source_record_url", LogicalType.STRING, True, "Enlace al registro original"),
    ColumnSpec("source_published_at", LogicalType.TIMESTAMP_UTC, True, "Publicación/actualización según la fuente"),
    ColumnSpec("retrieved_at", LogicalType.TIMESTAMP_UTC, False, "Momento de recuperación por HazardCommons"),
    ColumnSpec("source_file_sha256", LogicalType.STRING, True, "Checksum del artefacto de origen"),
    ColumnSpec("pipeline_version", LogicalType.STRING, False, "Versión del pipeline que lo procesó"),
    ColumnSpec("schema_version", LogicalType.STRING, False, "Versión de este contrato"),
)

MATCH_CANDIDATE_COLUMNS: tuple[ColumnSpec, ...] = (
    ColumnSpec("candidate_id", LogicalType.STRING, False, "Identificador determinista del par propuesto"),
    ColumnSpec("event_a_id", LogicalType.STRING, False, "Evento de la primera fuente"),
    ColumnSpec("event_a_source_id", LogicalType.STRING, False, "Fuente del evento A"),
    ColumnSpec("event_b_id", LogicalType.STRING, False, "Evento de la segunda fuente"),
    ColumnSpec("event_b_source_id", LogicalType.STRING, False, "Fuente del evento B"),
    ColumnSpec("method", LogicalType.STRING, False, "Método de generación de candidatos"),
    ColumnSpec("algorithm_version", LogicalType.STRING, False, "Versión del algoritmo"),
    ColumnSpec("score", LogicalType.FLOAT, True, "Puntuación de similitud 0-1 (no es probabilidad)"),
    ColumnSpec("decision", LogicalType.STRING, False, "MatchDecision; nunca 'confirmed' automáticamente"),
    ColumnSpec("time_delta_seconds", LogicalType.FLOAT, False, "Diferencia absoluta de hora de origen", "s"),
    ColumnSpec("distance_km", LogicalType.FLOAT, False, "Distancia epicentral entre ambos registros", "km"),
    ColumnSpec("magnitude_delta", LogicalType.FLOAT, True, "Diferencia absoluta de magnitud (tipos pueden diferir)"),
    ColumnSpec("thresholds", LogicalType.JSON, False, "Umbrales usados, visibles para el usuario"),
    ColumnSpec("transformation_id", LogicalType.STRING, False, "Transformación que generó el candidato"),
)

TRANSFORMATION_COLUMNS: tuple[ColumnSpec, ...] = (
    ColumnSpec("transformation_id", LogicalType.STRING, False, "Identificador de la ejecución"),
    ColumnSpec("operation_name", LogicalType.STRING, False, "Caso de uso ejecutado"),
    ColumnSpec("pipeline_version", LogicalType.STRING, False, "Versión del pipeline"),
    ColumnSpec("schema_version", LogicalType.STRING, False, "Versión de los contratos"),
    ColumnSpec("executed_at", LogicalType.TIMESTAMP_UTC, False, "Momento de ejecución"),
    ColumnSpec("operation_parameters", LogicalType.JSON, False, "Parámetros de la operación"),
    ColumnSpec("input_fingerprints", LogicalType.JSON, False, "SHA-256 de las entradas"),
    ColumnSpec("output_fingerprints", LogicalType.JSON, False, "SHA-256 de las salidas"),
    ColumnSpec("validation_summary", LogicalType.STRING, True, "Resumen de validación"),
)

SOURCE_RECORD_CHANGE_COLUMNS: tuple[ColumnSpec, ...] = (
    ColumnSpec("change_id", LogicalType.STRING, False, "Identificador determinista del cambio"),
    ColumnSpec("source_id", LogicalType.STRING, False, "Fuente que publicó el cambio"),
    ColumnSpec("source_record_id", LogicalType.STRING, False, "Registro original afectado"),
    ColumnSpec("field", LogicalType.STRING, False, "Campo normalizado que cambió"),
    ColumnSpec("value_before", LogicalType.JSON, True, "Valor en la recuperación anterior"),
    ColumnSpec("value_after", LogicalType.JSON, True, "Valor en la recuperación nueva"),
    ColumnSpec("retrieved_before", LogicalType.TIMESTAMP_UTC, False, "Recuperación donde se vio el valor anterior"),
    ColumnSpec("retrieved_after", LogicalType.TIMESTAMP_UTC, False, "Recuperación donde se observó el cambio"),
    ColumnSpec("attributed_to", LogicalType.STRING, False, "Siempre la fuente: HazardCommons no corrige datos"),
    ColumnSpec("transformation_id", LogicalType.STRING, False, "Ejecución que detectó el cambio"),
)

MATCH_REVIEW_COLUMNS: tuple[ColumnSpec, ...] = (
    ColumnSpec("review_id", LogicalType.STRING, False, "Identificador de la revisión"),
    ColumnSpec("candidate_id", LogicalType.STRING, False, "Candidato revisado"),
    ColumnSpec("decision", LogicalType.STRING, False, "confirmed o rejected"),
    ColumnSpec("reviewer", LogicalType.STRING, False, "Persona que revisó"),
    ColumnSpec("reason", LogicalType.STRING, False, "Evidencia o motivo de la decisión"),
    ColumnSpec("reviewed_at", LogicalType.TIMESTAMP_UTC, False, "Momento de la revisión"),
)

SERIES_OBSERVATION_COLUMNS: tuple[ColumnSpec, ...] = (
    ColumnSpec("observation_id", LogicalType.STRING, False, "Serie + inicio del periodo"),
    ColumnSpec("series_id", LogicalType.STRING, False, "Serie temporal (fuente, variable y lugar)"),
    ColumnSpec("variable", LogicalType.STRING, False, "Variable medida o modelada"),
    ColumnSpec("period_start", LogicalType.DATE, False, "Inicio del periodo (UTC)"),
    ColumnSpec("period_end", LogicalType.DATE, False, "Fin del periodo (UTC, inclusivo)"),
    ColumnSpec("value", LogicalType.FLOAT, True, "Valor; nulo si la fuente no lo publica (nunca 0)"),
    ColumnSpec(
        "value_status", LogicalType.STRING, False, "ValueStatus: reported, estimated_by_source (modelos), unknown..."
    ),
    ColumnSpec("unit", LogicalType.STRING, True, "Unidad del valor"),
    ColumnSpec("location_id", LogicalType.STRING, True, "Lugar configurado; nulo para índices globales"),
    ColumnSpec("latitude", LogicalType.FLOAT, True, "Latitud solicitada", "degrees"),
    ColumnSpec("longitude", LogicalType.FLOAT, True, "Longitud solicitada", "degrees"),
    ColumnSpec("attributes", LogicalType.JSON, False, "Campos propios de la fuente (modelo, celda, etc.)"),
    ColumnSpec("source_id", LogicalType.STRING, False, "Fuente registrada"),
    ColumnSpec("source_record_id", LogicalType.STRING, False, "Identificador del registro en la fuente"),
    ColumnSpec("source_record_url", LogicalType.STRING, True, "Consulta exacta que produjo el valor"),
    ColumnSpec("retrieved_at", LogicalType.TIMESTAMP_UTC, False, "Momento de recuperación"),
    ColumnSpec("source_file_sha256", LogicalType.STRING, True, "Checksum del artefacto de origen"),
    ColumnSpec("pipeline_version", LogicalType.STRING, False, "Versión del pipeline"),
    ColumnSpec("schema_version", LogicalType.STRING, False, "Versión de este contrato"),
)

ENSO_PHASE_COLUMNS: tuple[ColumnSpec, ...] = (
    ColumnSpec("season_id", LogicalType.STRING, False, "Trimestre móvil ONI (p. ej. SON 2026)"),
    ColumnSpec("period_start", LogicalType.DATE, False, "Primer día del trimestre"),
    ColumnSpec("period_end", LogicalType.DATE, False, "Último día del trimestre"),
    ColumnSpec("oni_anomaly", LogicalType.FLOAT, False, "Anomalía ONI publicada por NOAA", "°C"),
    ColumnSpec("phase", LogicalType.STRING, False, "el_nino, la_nina o neutral (derivado)"),
    ColumnSpec("is_provisional", LogicalType.STRING, False, "true si la racha aún no suma las temporadas exigidas"),
    ColumnSpec("strength", LogicalType.STRING, True, "Intensidad por convención de uso común (no oficial de NOAA)"),
    ColumnSpec("consecutive_seasons", LogicalType.INTEGER, False, "Temporadas seguidas sobre el umbral en la racha"),
    ColumnSpec("method", LogicalType.STRING, False, "Regla aplicada, con umbral y número de temporadas"),
    ColumnSpec("value_status", LogicalType.STRING, False, "Siempre derived: lo calcula HazardCommons"),
    ColumnSpec("transformation_id", LogicalType.STRING, False, "Ejecución que lo calculó"),
)

SITUATION_REPORT_COLUMNS: tuple[ColumnSpec, ...] = (
    ColumnSpec("document_id", LogicalType.STRING, False, "Identificador del enlace (publicación + título + URL)"),
    ColumnSpec("title", LogicalType.STRING, False, "Título del enlace tal como lo publica la fuente"),
    ColumnSpec("territory", LogicalType.STRING, True, "Territorio extraído del título (texto original)"),
    ColumnSpec("province", LogicalType.STRING, True, "Provincia de Ecuador normalizada a partir del territorio"),
    ColumnSpec("territorial_scope", LogicalType.STRING, True, "nacional, provincial, local o desconocido"),
    ColumnSpec("report_number", LogicalType.INTEGER, True, "Número de informe extraído del título"),
    ColumnSpec("period_start", LogicalType.DATE, True, "Inicio del periodo que declara el título"),
    ColumnSpec("period_end", LogicalType.DATE, True, "Fin del periodo o fecha de corte que declara el título"),
    ColumnSpec("document_url", LogicalType.STRING, False, "URL oficial del documento"),
    ColumnSpec("document_format", LogicalType.STRING, False, "Formato del documento (pdf, xlsx...)"),
    ColumnSpec("published_at", LogicalType.TIMESTAMP_UTC, False, "Publicación de la página que lo enlaza"),
    ColumnSpec("modified_at", LogicalType.TIMESTAMP_UTC, True, "Última modificación de esa página"),
    ColumnSpec("collection_title", LogicalType.STRING, True, "Título de la página que agrupa los informes"),
    ColumnSpec("collection_url", LogicalType.STRING, True, "URL de esa página"),
    ColumnSpec("quality_flags", LogicalType.JSON, False, "Inconsistencias detectadas en la propia fuente"),
    ColumnSpec("source_id", LogicalType.STRING, False, "Fuente registrada"),
    ColumnSpec("source_record_id", LogicalType.STRING, False, "Identificador del registro en la fuente"),
    ColumnSpec("retrieved_at", LogicalType.TIMESTAMP_UTC, False, "Momento de recuperación"),
    ColumnSpec("source_file_sha256", LogicalType.STRING, True, "Checksum del artefacto de origen"),
    ColumnSpec("pipeline_version", LogicalType.STRING, False, "Versión del pipeline"),
    ColumnSpec("schema_version", LogicalType.STRING, False, "Versión de este contrato"),
)

TERRITORIAL_UNIT_COLUMNS: tuple[ColumnSpec, ...] = (
    ColumnSpec("unit_id", LogicalType.STRING, False, "Identificador (país + nivel + código oficial)"),
    ColumnSpec("code", LogicalType.STRING, False, "Código oficial (DPA en Ecuador)"),
    ColumnSpec("name", LogicalType.STRING, False, "Nombre oficial"),
    ColumnSpec("level", LogicalType.STRING, False, "Nivel administrativo (canton, provincia...)"),
    ColumnSpec("parent_code", LogicalType.STRING, True, "Código de la unidad superior"),
    ColumnSpec("parent_name", LogicalType.STRING, True, "Nombre de la unidad superior"),
    ColumnSpec("reference_latitude", LogicalType.FLOAT, False, "Punto representativo dentro del polígono", "degrees"),
    ColumnSpec("reference_longitude", LogicalType.FLOAT, False, "Punto representativo dentro del polígono", "degrees"),
    ColumnSpec("reference_point_method", LogicalType.STRING, False, "Cómo se calculó el punto (derivado)"),
    ColumnSpec("boundary_version", LogicalType.STRING, True, "Versión/año de los límites oficiales"),
    ColumnSpec("area_km2", LogicalType.FLOAT, True, "Área calculada del polígono (derivada)", "km2"),
    ColumnSpec("source_id", LogicalType.STRING, False, "Fuente registrada"),
    ColumnSpec("source_record_id", LogicalType.STRING, False, "Identificador del registro en la fuente"),
    ColumnSpec("retrieved_at", LogicalType.TIMESTAMP_UTC, False, "Momento de recuperación"),
    ColumnSpec("source_file_sha256", LogicalType.STRING, True, "Checksum del artefacto de origen"),
    ColumnSpec("pipeline_version", LogicalType.STRING, False, "Versión del pipeline"),
    ColumnSpec("schema_version", LogicalType.STRING, False, "Versión de este contrato"),
)

REPORTED_FIGURE_COLUMNS: tuple[ColumnSpec, ...] = (
    ColumnSpec("figure_id", LogicalType.STRING, False, "Documento + indicador"),
    ColumnSpec("document_id", LogicalType.STRING, False, "Informe del que se extrajo (situation-reports)"),
    ColumnSpec("indicator", LogicalType.STRING, False, "Indicador del vocabulario controlado de la fuente"),
    ColumnSpec("indicator_label", LogicalType.STRING, False, "Etiqueta tal como aparece en el documento"),
    ColumnSpec("value", LogicalType.FLOAT, False, "Cifra publicada"),
    ColumnSpec("unit", LogicalType.STRING, False, "Unidad (personas, viviendas, km...)"),
    ColumnSpec("value_status", LogicalType.STRING, False, "reported o estimated_by_source (según la propia fuente)"),
    ColumnSpec("source_note", LogicalType.STRING, True, "Aclaración de la fuente sobre la cifra (p. ej. asterisco)"),
    ColumnSpec("territory", LogicalType.STRING, True, "Territorio del informe"),
    ColumnSpec("province", LogicalType.STRING, True, "Provincia normalizada del informe"),
    ColumnSpec("territorial_scope", LogicalType.STRING, True, "nacional, provincial, local"),
    ColumnSpec("period_start", LogicalType.DATE, True, "Inicio del periodo del informe"),
    ColumnSpec("period_end", LogicalType.DATE, True, "Fin del periodo o fecha de corte del informe"),
    ColumnSpec("page_number", LogicalType.INTEGER, False, "Página del documento"),
    ColumnSpec("evidence", LogicalType.STRING, False, "Fragmento de texto del que sale la cifra"),
    ColumnSpec("document_url", LogicalType.STRING, False, "URL oficial del documento"),
    ColumnSpec("document_sha256", LogicalType.STRING, False, "Checksum del documento leído"),
    ColumnSpec("extracted_at", LogicalType.TIMESTAMP_UTC, False, "Momento de la extracción"),
    ColumnSpec("transformation_id", LogicalType.STRING, False, "Ejecución que la extrajo"),
)

FIGURE_REVIEW_COLUMNS: tuple[ColumnSpec, ...] = (
    ColumnSpec("review_id", LogicalType.STRING, False, "Identificador de la revisión"),
    ColumnSpec("figure_id", LogicalType.STRING, False, "Cifra revisada"),
    ColumnSpec("decision", LogicalType.STRING, False, "confirmed o rejected"),
    ColumnSpec("reviewer", LogicalType.STRING, False, "Persona que revisó contra el PDF"),
    ColumnSpec("reason", LogicalType.STRING, False, "Evidencia o motivo"),
    ColumnSpec("reviewed_at", LogicalType.TIMESTAMP_UTC, False, "Momento de la revisión"),
)

DATASET_CONTRACTS: dict[str, tuple[ColumnSpec, ...]] = {
    PHYSICAL_EVENTS: PHYSICAL_EVENT_COLUMNS,
    MATCH_CANDIDATES: MATCH_CANDIDATE_COLUMNS,
    TRANSFORMATIONS: TRANSFORMATION_COLUMNS,
    SOURCE_RECORD_CHANGES: SOURCE_RECORD_CHANGE_COLUMNS,
    MATCH_REVIEWS: MATCH_REVIEW_COLUMNS,
    SERIES_OBSERVATIONS: SERIES_OBSERVATION_COLUMNS,
    ENSO_PHASES: ENSO_PHASE_COLUMNS,
    SITUATION_REPORTS: SITUATION_REPORT_COLUMNS,
    TERRITORIAL_UNITS: TERRITORIAL_UNIT_COLUMNS,
    REPORTED_FIGURES: REPORTED_FIGURE_COLUMNS,
    FIGURE_REVIEWS: FIGURE_REVIEW_COLUMNS,
}


def render_data_dictionary(dataset_ids: Iterable[str]) -> str:
    lines = [f"# Diccionario de datos (esquema {SCHEMA_VERSION})"]
    for dataset_id in dataset_ids:
        lines += [
            "",
            f"## `{dataset_id}`",
            "",
            "| Columna | Tipo | Unidad | Nulo | Descripción |",
            "|---|---|---|---|---|",
        ]
        for column in DATASET_CONTRACTS[dataset_id]:
            nullable = "sí" if column.nullable else "no"
            lines.append(
                f"| `{column.name}` | {column.logical_type} | {column.unit or '—'} | {nullable} | {column.description} |"
            )
    return "\n".join(lines) + "\n"
