"""
Шаг Load: загрузка данных в целевую систему.

Загружает Parquet файл из S3 и записывает данные
во временную таблицу в Greenplum.
"""
from typing import Any
import pandas as pd
from datetime import datetime
from src.steps.load.base_load import BaseLoad
from src.managers import S3Manager, GreenplumManager
from src.sql.load_create_schema import LOAD_CREATE_SCHEMA
from src.sql.load_drop_temp_table import LOAD_DROP_TEMP_TABLE
from src.sql.load_create_temp_table import LOAD_CREATE_TEMP_TABLE
from src.sql.load_count_records import LOAD_COUNT_RECORDS


class ExampleLoad(BaseLoad):
    """Загрузка данных из S3 в Greenplum."""
    
    def __init__(
        self,
        s3_manager: S3Manager,
        gp_manager: GreenplumManager
    ):
        """Инициализация с внедрением зависимостей."""
        super().__init__()
        self.s3_manager = s3_manager
        self.gp_manager = gp_manager
        
        # Конфигурация
        self.s3_bucket = "etl-data"
        self.target_schema = "staging"
        self.target_table = "temp_combined_data"
    
    def load(self, data: str) -> None:
        """
        Загружает данные из S3 в Greenplum.
        
        Args:
            data: Путь к файлу в S3 (результат transform)
        """
        self.logger.info(f"Начало загрузки данных из S3 в Greenplum")
        self.logger.info(f"Источник: s3://{self.s3_bucket}/{data}")
        
        # Загрузка данных из S3
        df = self._load_from_s3(data)
        
        # Загрузка данных в Greenplum
        self._load_to_greenplum(df)
        
        self.logger.info("Загрузка данных завершена успешно")
    
    def _load_from_s3(self, s3_key: str) -> pd.DataFrame:
        """
        Загрузка Parquet файла из S3.
        
        Args:
            s3_key: Путь к файлу в S3
            
        Returns:
            DataFrame с данными
        """
        self.logger.info(f"Загрузка файла из S3: {s3_key}")
        
        # Подключение к S3
        self.s3_manager.connect()
        
        # Скачивание файла
        local_path = f"/tmp/{s3_key.split('/')[-1]}"
        self.s3_manager.download_file(self.s3_bucket, s3_key, local_path)
        
        # Чтение Parquet
        df = pd.read_parquet(local_path, engine='pyarrow')
        self.logger.info(f"Загружено {len(df)} записей из S3")
        
        # Удаление временного файла
        import os
        os.remove(local_path)
        
        return df
    
    def _load_to_greenplum(self, df: pd.DataFrame) -> None:
        """
        Загрузка данных во временную таблицу Greenplum.
        
        Args:
            df: DataFrame с данными для загрузки
        """
        self.logger.info(f"Загрузка {len(df)} записей в Greenplum")
        
        # Подключение к Greenplum
        self.gp_manager.connect()
        
        # Создание временной таблицы
        self._create_temp_table(df)
        
        # Загрузка данных
        full_table_name = f"{self.target_schema}.{self.target_table}"
        self.gp_manager.write_dataframe(df, full_table_name, if_exists='replace')
        
        # Получение статистики
        count_query = LOAD_COUNT_RECORDS.format(table_name=full_table_name)
        result = self.gp_manager.read(count_query)
        loaded_count = result[0]['cnt'] if result else 0
        
        self.logger.info(f"Данные успешно загружены в {full_table_name}")
        self.logger.info(f"Количество записей в таблице: {loaded_count}")
        
        # Закрытие соединения
        self.gp_manager.disconnect()
    
    def _create_temp_table(self, df: pd.DataFrame) -> None:
        """
        Создание временной таблицы в Greenplum.
        
        Args:
            df: DataFrame для определения структуры таблицы
        """
        full_table_name = f"{self.target_schema}.{self.target_table}"
        
        # Создание схемы если не существует
        create_schema_sql = LOAD_CREATE_SCHEMA.format(schema_name=self.target_schema)
        self.gp_manager.execute(create_schema_sql)
        
        # Удаление таблицы если существует
        drop_table_sql = LOAD_DROP_TEMP_TABLE.format(table_name=full_table_name)
        self.gp_manager.execute(drop_table_sql)
        
        # Определение типов колонок
        column_definitions = []
        for col_name, dtype in df.dtypes.items():
            if dtype == 'object':
                col_type = 'TEXT'
            elif dtype == 'int64':
                col_type = 'BIGINT'
            elif dtype == 'float64':
                col_type = 'DOUBLE PRECISION'
            elif dtype == 'datetime64[ns]':
                col_type = 'TIMESTAMP'
            else:
                col_type = 'TEXT'
            
            column_definitions.append(f"{col_name} {col_type}")
        
        # Создание таблицы
        create_table_sql = LOAD_CREATE_TEMP_TABLE.format(
            table_name=full_table_name,
            column_definitions=', '.join(column_definitions)
        )
        
        self.gp_manager.execute(create_table_sql)
        self.logger.info(f"Временная таблица {full_table_name} создана")


if __name__ == "__main__":
    """Точка входа для запуска шага загрузки."""
    from src.utils.logger import get_logger
    from src.managers import s3_manager, gp_manager
    
    logger = get_logger(__name__)
    
    # Имитация входных данных (обычно приходят из шага transform)
    input_data = "processed/combined_20240101_120000.parquet"
    
    # Создание и запуск шага загрузки
    loader = ExampleLoad(s3_manager=s3_manager, gp_manager=gp_manager)
    loader.run(input_data)
    
    logger.info("Шаг загрузки завершен")
