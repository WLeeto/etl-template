"""
Шаг Transform: трансформация данных.

Загружает Parquet файлы из S3, объединяет их в один DataFrame,
применяет трансформации и сохраняет результат обратно в S3.
"""
from typing import Any, Dict
import pandas as pd
from datetime import datetime
from src.steps.transform.base_transform import BaseTransform
from src.managers import S3Manager


class ExampleTransform(BaseTransform):
    """Объединение и трансформация данных из нескольких источников."""
    
    def __init__(self, s3_manager: S3Manager):
        """Инициализация с внедрением зависимостей."""
        super().__init__()
        self.s3_manager = s3_manager
        
        # Конфигурация путей в S3
        self.s3_bucket = "etl-data"
        self.s3_temp_prefix = "temp/"
        self.s3_processed_prefix = "processed/"
        self.transformation_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def transform(self, data: Dict[str, str]) -> str:
        """
        Объединяет и трансформирует данные из S3.
        
        Args:
            data: Словарь с путями к файлам в S3 (результат extract)
            
        Returns:
            Путь к объединенному файлу в S3
        """
        self.logger.info("Начало трансформации данных")
        
        # Подключение к S3
        self.s3_manager.connect()
        
        # Загрузка всех Parquet файлов из S3
        dataframes = []
        for source, s3_key in data.items():
            self.logger.info(f"Загрузка данных из {source}: {s3_key}")
            df = self._load_parquet_from_s3(s3_key)
            
            # Добавление метаданных об источнике
            df['source'] = source
            df['extracted_at'] = datetime.now()
            
            dataframes.append(df)
            self.logger.info(f"Загружено {len(df)} записей из {source}")
        
        # Объединение всех DataFrame
        self.logger.info("Объединение данных из всех источников")
        combined_df = pd.concat(dataframes, ignore_index=True)
        self.logger.info(f"Всего записей после объединения: {len(combined_df)}")
        
        # Применение трансформаций
        transformed_df = self._apply_transformations(combined_df)
        
        # Сохранение результата в S3
        output_s3_key = f"{self.s3_processed_prefix}combined_{self.transformation_timestamp}.parquet"
        self._save_parquet_to_s3(transformed_df, output_s3_key)
        
        self.logger.info(f"Трансформация завершена. Результат: {output_s3_key}")
        return output_s3_key
    
    def _load_parquet_from_s3(self, s3_key: str) -> pd.DataFrame:
        """
        Загрузка Parquet файла из S3.
        
        Args:
            s3_key: Путь к файлу в S3
            
        Returns:
            DataFrame с данными
        """
        # Скачивание файла из S3
        local_path = f"/tmp/{s3_key.split('/')[-1]}"
        self.s3_manager.download_file(self.s3_bucket, s3_key, local_path)
        
        # Чтение Parquet
        df = pd.read_parquet(local_path, engine='pyarrow')
        
        # Удаление временного файла
        import os
        os.remove(local_path)
        
        return df
    
    def _apply_transformations(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Применение бизнес-логики трансформации.
        
        Args:
            df: Исходный DataFrame
            
        Returns:
            Трансформированный DataFrame
        """
        self.logger.info("Применение трансформаций")
        
        # Удаление дубликатов по user_id (если колонка существует)
        if 'user_id' in df.columns:
            initial_count = len(df)
            df = df.drop_duplicates(subset=['user_id'], keep='last')
            removed_count = initial_count - len(df)
            self.logger.info(f"Удалено {removed_count} дубликатов")
        
        # Добавление вычисляемых полей
        df['processed_at'] = datetime.now()
        df['record_hash'] = df.apply(lambda row: hash(tuple(row)), axis=1)
        
        # Фильтрация невалидных записей
        initial_count = len(df)
        df = df.dropna(subset=['user_id'] if 'user_id' in df.columns else [])
        filtered_count = initial_count - len(df)
        if filtered_count > 0:
            self.logger.info(f"Отфильтровано {filtered_count} невалидных записей")
        
        self.logger.info(f"Трансформация завершена. Итоговых записей: {len(df)}")
        return df
    
    def _save_parquet_to_s3(self, df: pd.DataFrame, s3_key: str) -> None:
        """
        Сохранение DataFrame в Parquet и загрузка в S3.
        
        Args:
            df: DataFrame для сохранения
            s3_key: Путь в S3
        """
        # Сохранение во временный файл
        local_path = f"/tmp/{s3_key.split('/')[-1]}"
        df.to_parquet(local_path, index=False, engine='pyarrow')
        
        # Загрузка в S3
        self.s3_manager.upload_file(local_path, self.s3_bucket, s3_key)
        self.logger.info(f"Файл сохранен в S3: s3://{self.s3_bucket}/{s3_key}")
        
        # Удаление временного файла
        import os
        os.remove(local_path)


if __name__ == "__main__":
    """Точка входа для запуска шага трансформации."""
    from src.utils.logger import get_logger
    from src.managers import s3_manager
    
    logger = get_logger(__name__)
    
    # Имитация входных данных (обычно приходят из шага extract)
    input_data = {
        "clickhouse": "temp/clickhouse_20240101_120000.parquet",
        "greenplum": "temp/greenplum_20240101_120000.parquet",
        "s3": "temp/s3_20240101_120000.parquet"
    }
    
    # Создание и запуск шага трансформации
    transformer = ExampleTransform(s3_manager=s3_manager)
    result = transformer.run(input_data)
    
    # Вывод результата
    logger.info(f"Результат трансформации: {result}")
