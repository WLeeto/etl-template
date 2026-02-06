# Извлечение активных пользователей из Greenplum

EXTRACT_GREENPLUM_USERS = """
SELECT 
    user_id,
    user_name,
    registration_date,
    status
FROM users
WHERE is_active = true
"""
