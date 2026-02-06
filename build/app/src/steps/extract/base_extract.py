"""
Base class for Extract steps.
"""
from abc import ABC, abstractmethod
from typing import Any, Optional
from src.utils.logger import get_logger
from src.managers import S3Manager, ClickHouseManager, GreenplumManager


class BaseExtract(ABC):
    """Base class for all Extract steps."""
    
    def __init__(
        self,
        s3_manager: Optional[S3Manager] = None,
        ch_manager: Optional[ClickHouseManager] = None,
        gp_manager: Optional[GreenplumManager] = None
    ):
        """
        Initialize Extract step with optional dependency injection.
        
        Args:
            s3_manager: Optional S3 manager instance
            ch_manager: Optional ClickHouse manager instance
            gp_manager: Optional Greenplum manager instance
        """
        self.logger = get_logger(self.__class__.__name__)
        self.s3_manager = s3_manager
        self.ch_manager = ch_manager
        self.gp_manager = gp_manager
    
    @abstractmethod
    def extract(self) -> Any:
        """
        Extract data from source.
        
        Returns:
            Extracted data
        """
        pass
    
    def run(self) -> Any:
        """
        Run extract step with logging.
        
        Returns:
            Extracted data
        """
        self.logger.info(f"Starting extract step: {self.__class__.__name__}")
        try:
            data = self.extract()
            self.logger.info(f"Extract step completed successfully: {self.__class__.__name__}")
            return data
        except Exception as e:
            self.logger.error(f"Extract step failed: {self.__class__.__name__} - {str(e)}")
            raise
