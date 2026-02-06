"""
Base class for Load steps.
"""
from abc import ABC, abstractmethod
from typing import Any
from src.utils.logger import get_logger


class BaseLoad(ABC):
    """Base class for all Load steps."""
    
    def __init__(self):
        """Initialize Load step."""
        self.logger = get_logger(self.__class__.__name__)
    
    @abstractmethod
    def load(self, data: Any) -> None:
        """
        Load data to destination.
        
        Args:
            data: Data to load
        """
        pass
    
    def run(self, data: Any) -> None:
        """
        Run load step with logging.
        
        Args:
            data: Data to load
        """
        self.logger.info(f"Starting load step: {self.__class__.__name__}")
        try:
            self.load(data)
            self.logger.info(f"Load step completed successfully: {self.__class__.__name__}")
        except Exception as e:
            self.logger.error(f"Load step failed: {self.__class__.__name__} - {str(e)}")
            raise
