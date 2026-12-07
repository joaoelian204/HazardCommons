"""Consultas SQL locales con DuckDB: cada consulta abre una conexión nueva y expone como vistas los Parquet configurados que existan.

Las vistas no admiten parámetros preparados, por eso el nombre se valida y la ruta se escapa como literal SQL.
La sesión se fija en UTC para que los resultados no dependan de la zona horaria de la máquina.
"""

from __future__ import annotations

import glob
import re
from collections.abc import Mapping, Sequence
from typing import Any

import duckdb

from hazardcommons_core.ports import QueryError

IN_MEMORY_DATABASE = ":memory:"
VIEW_NAME_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _sql_string_literal(text: str) -> str:
    return "'" + text.replace("'", "''") + "'"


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
            for view_name in self.available_views():
                parquet_glob = _sql_string_literal(self._views[view_name])
                connection.execute(
                    f"CREATE OR REPLACE VIEW {view_name} AS "
                    f"SELECT * FROM read_parquet({parquet_glob}, hive_partitioning = true)"
                )
            try:
                cursor = connection.execute(sql, list(params or []))
            except duckdb.Error as error:
                raise QueryError(str(error).splitlines()[0]) from error
            column_names = [column[0] for column in cursor.description or []]
            return [dict(zip(column_names, row, strict=True)) for row in cursor.fetchall()]
