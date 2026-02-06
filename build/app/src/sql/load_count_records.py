# Подсчет количества записей в таблице

LOAD_COUNT_RECORDS = """
SELECT COUNT(*) as cnt FROM {table_name}
"""
