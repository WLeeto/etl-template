# Создание временной таблицы в Greenplum

LOAD_CREATE_TEMP_TABLE = """
CREATE TABLE {table_name} (
    {column_definitions}
)
DISTRIBUTED RANDOMLY
"""
