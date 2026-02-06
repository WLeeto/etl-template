"""
Шаг Extract: извлечение данных из источников.

Извлекает данные из S3, Greenplum и ClickHouse,
сохраняет результаты в формате Parquet в S3 (temp/).
"""
from typing import Any, Dict
import pandas as pd
from datetime import datetime
from src.steps.extract.base_extract import BaseExtract
from src.managers import S3Manager, ClickHouseManager, GreenplumManager
from src.sql.extract_clickhouse_events import EXTRACT_CLICKHOUSE_EVENTS
from src.sql.extract_greenplum_users import EXTRACT_GREENPLUM_USERS


class ExampleExtract(BaseExtract):
    """Извлечение данных из нескольких источников и сохранение в S3."""
    
    def __init__(
        self,
        s3_manager: S3Manager,
        ch_manager: ClickHouseManager,
        gp_manager: GreenplumManager
    ):
        """Инициализация с внедрением зависимостей."""
        super().__init__()
        self.s3_manager = s3_manager
        self.ch_manager = ch_manager
        self.gp_manager = gp_manager
        
        # Конфигурация путей в S3
        self.s3_bucket = "etl-data"
        self.s3_temp_prefix = "temp/"
        self.extraction_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def extract(self) -> Dict[str, str]:
        """
        Извлекает данные из источников и сохраняет в S3.
        
        Returns:
            Словарь с путями к сохраненным файлам в S3
        """
        self.logger.info("Начало извлечения данных из источников")
        
        saved_files = {}
        
        # Извлечение данных из ClickHouse
        saved_files['clickhouse'] = self._extract_from_clickhouse()
        
        # Извлечение данных из Greenplum
        saved_files['greenplum'] = self._extract_from_greenplum()
        
        # Извлечение данных из S3
        saved_files['s3'] = self._extract_from_s3()
        
        self.logger.info(f"Извлечение завершено. Сохранено {len(saved_files)} файлов")
        return saved_files
    
    def _extract_from_clickhouse(self) -> str:
        """Извлечение данных из ClickHouse и сохранение в Parquet."""
        self.logger.info("Извлечение данных из ClickHouse")
        
        # Подключение к ClickHouse
        self.ch_manager.connect()
        
        # Получение данных в виде DataFrame
        df = self.ch_manager.read_to_dataframe(EXTRACT_CLICKHOUSE_EVENTS)
        self.logger.info(f"Извлечено {len(df)} записей из ClickHouse")
        
        # Закрытие соединения
        self.ch_manager.disconnect()
        
        # Сохранение в Parquet и загрузка в S3
        s3_key = f"{self.s3_temp_prefix}clickhouse_{self.extraction_timestamp}.parquet"
        self._save_to_s3_parquet(df, s3_key)
        
        return s3_key
    
    def _extract_from_greenplum(self) -> str:
        """Извлечение данных из Greenplum и сохранение в Parquet."""
        self.logger.info("Извлечение данных из Greenplum")
        
        # Подключение к Greenplum
        self.gp_manager.connect()
        
        # Получение данных в виде DataFrame
        df = self.gp_manager.read_to_dataframe(EXTRACT_GREENPLUM_USERS)
        self.logger.info(f"Извлечено {len(df)} записей из Greenplum")
        
        # Закрытие соединения
        self.gp_manager.disconnect()
        
        # Сохранение в Parquet и загрузка в S3
        s3_key = f"{self.s3_temp_prefix}greenplum_{self.extraction_timestamp}.parquet"
        self._save_to_s3_parquet(df, s3_key)
        
        return s3_key
    
    def _extract_from_s3(self) -> str:
        """Извлечение данных из S3 и пересохранение в Parquet."""
        self.logger.info("Извлечение данных из S3")
        
        # Подключение к S3
        self.s3_manager.connect()
        
        # Чтение CSV файла из S3
        source_key = "raw/transactions.csv"
        df = self.s3_manager.read_csv(source_key)
        self.logger.info(f"Извлечено {len(df)} записей из S3")
        
        # Сохранение в Parquet и загрузка в S3
        s3_key = f"{self.s3_temp_prefix}s3_{self.extraction_timestamp}.parquet"
        self._save_to_s3_parquet(df, s3_key)
        
        return s3_key
    
    def _save_to_s3_parquet(self, df: pd.DataFrame, s3_key: str) -> None:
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
    """Точка входа для запуска шага извлечения."""
    from src.utils.logger import get_logger
    from src.managers import s3_manager, ch_manager, gp_manager
    
    logger = get_logger(__name__)
    
    # Создание и запуск шага извлечения
    extractor = ExampleExtract(
        s3_manager=s3_manager,
        ch_manager=ch_manager,
        gp_manager=gp_manager
    )
    result = extractor.run()
    
    # Вывод результатов
    logger.info("Результаты извлечения:")
    for source, s3_path in result.items():
        logger.info(f"  {source}: {s3_path}")
