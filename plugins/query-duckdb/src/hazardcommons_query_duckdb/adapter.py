"""Consultas SQL locales con DuckDB: cada consulta abre una conexión nueva y expone como vistas los Parquet configurados que existan.

Las vistas no admiten parámetros preparados, por eso el nombre se valida y la ruta se escapa como literal SQL.
La sesión se fija en UTC para que los resultados no dependan de la zona horaria de la máquina. Si un dataset con
contrato aún no tiene archivos, su vista se crea vacía con las columnas del contrato para que las consultas no fallen.
"""

from __future__ import annotations

import glob
import re
from collections.abc import Mapping, Sequence
from typing import Any

import duckdb

from hazardcommons_core.domain.contracts import DATASET_CONTRACTS, LogicalType
from hazardcommons_core.ports import QueryError

IN_MEMORY_DATABASE = ":memory:"
DUCKDB_TYPE_BY_LOGICAL_TYPE = {
    LogicalType.STRING: "VARCHAR",
    LogicalType.JSON: "VARCHAR",
    LogicalType.FLOAT: "DOUBLE",
    LogicalType.INTEGER: "BIGINT",
    LogicalType.DATE: "DATE",
    LogicalType.TIMESTAMP_UTC: "TIMESTAMPTZ",
}
VIEW_NAME_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _sql_string_literal(text: str) -> str:
    return "'" + text.replace("'", "''") + "'"


def _contract_for(parquet_glob: str) -> str | None:
    return next((segment for segment in parquet_glob.split("/") if segment in DATASET_CONTRACTS), None)


def _empty_view_select(dataset_id: str) -> str:
    columns = ", ".join(
        f"CAST(NULL AS {DUCKDB_TYPE_BY_LOGICAL_TYPE[column.logical_type]}) AS {column.name}"
        for column in DATASET_CONTRACTS[dataset_id]
    )
    return f"SELECT {columns} WHERE false"


class DuckDBQueryEngine:
    def __init__(self, *, database: str, read_only: bool, views: Mapping[str, str]) -> None:
        self._database = database
        self._read_only = read_only and database != IN_MEMORY_DATABASE
        invalid_names = [name for name in views if not VIEW_NAME_PATTERN.match(name)]
        if invalid_names:
            raise ValueError(f"Nombres de vista inválidos: {invalid_names}")
        self._views = dict(views)

    def available_views(self) -> list[str]:
        return [name for name, pattern in self._views.items() if glob.glob(pattern, recursive=True)]

    def query(self, sql: str, params: Sequence[Any] | None = None) -> list[Mapping[str, Any]]:
        with duckdb.connect(self._database, read_only=self._read_only) as connection:
            connection.execute("SET TimeZone = 'UTC'")
            available = set(self.available_views())
            for view_name, parquet_glob in self._views.items():
                if view_name in available:
                    source = (
                        f"SELECT * FROM read_parquet({_sql_string_literal(parquet_glob)}, hive_partitioning = true)"
                    )
                elif dataset_id := _contract_for(parquet_glob):
                    source = _empty_view_select(dataset_id)
                else:
                    continue
                connection.execute(f"CREATE OR REPLACE VIEW {view_name} AS {source}")
            try:
                cursor = connection.execute(sql, list(params or []))
            except duckdb.Error as error:
                raise QueryError(str(error).splitlines()[0]) from error
            column_names = [column[0] for column in cursor.description or []]
            return [dict(zip(column_names, row, strict=True)) for row in cursor.fetchall()]
