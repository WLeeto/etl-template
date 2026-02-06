"""
Base class for Extract steps.
"""
from abc import ABC, abstractmethod
from typing import Any
from src.utils.logger import get_logger


class BaseExtract(ABC):
    """Base class for all Extract steps."""
    
    def __init__(self):
        """Initialize Extract step."""
        self.logger = get_logger(self.__class__.__name__)
    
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
