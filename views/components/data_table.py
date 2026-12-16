"""Tabla generica del estandar."""

from standard import Standard as stx


def data_table(columns, rows):
    """`columns` son etiquetas; `rows`, secuencias de valores."""
    keys = [f"c{i}" for i in range(len(columns))]
    return stx.DataTable(
        [stx.TableColumn(k, label) for k, label in zip(keys, columns)],
        [{k: str(v) for k, v in zip(keys, row)} for row in rows],
    )
