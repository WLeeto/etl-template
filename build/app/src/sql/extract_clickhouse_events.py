# Извлечение событий пользователей из ClickHouse

EXTRACT_CLICKHOUSE_EVENTS = """
SELECT 
    user_id,
    event_name,
    event_timestamp,
    properties
FROM events
WHERE event_date = today()
"""
