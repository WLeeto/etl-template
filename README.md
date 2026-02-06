# ETL Template - Структура проекта

```
etl-template/
├── dag_template.py              # Airflow DAG с конфигурацией пайплайна
│
└── build/
    ├── Dockerfile               # Docker образ для запуска в Kubernetes
    ├── .dockerignore
    │
    └── app/
        ├── requirements.txt     # Python зависимости
        │
        └── src/
            ├── __init__.py
            │
            ├── config/          # Конфигурация приложения
            │   └── __init__.py
            │
            ├── managers/        # Менеджеры для работы с внешними системами
            │   ├── __init__.py
            │   ├── clickhouse_manager.py
            │   ├── greenplum_manager.py
            │   └── s3_manager.py
            │
            ├── sql/             # SQL запросы (глобальные переменные)
            │
            ├── steps/           # ETL шаги
            │   ├── __init__.py
            │   │
            │   ├── extract/     # Извлечение данных
            │   │   ├── __init__.py
            │   │   ├── base_extract.py
            │   │   └── example_extract.py
            │   │
            │   ├── transform/   # Трансформация данных
            │   │   ├── __init__.py
            │   │   ├── base_transform.py
            │   │   └── example_transform.py
            │   │
            │   └── load/        # Загрузка данных
            │       ├── __init__.py
            │       ├── base_load.py
            │       └── example_load.py
            │
            └── utils/           # Утилиты
                ├── __init__.py
                └── logger.py
```
