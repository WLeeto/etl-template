"""
Base class for Transform steps.
"""
from abc import ABC, abstractmethod
from typing import Any
from src.utils.logger import get_logger


class BaseTransform(ABC):
    """Base class for all Transform steps."""
    
    def __init__(self):
        """Initialize Transform step."""
        self.logger = get_logger(self.__class__.__name__)
    
    @abstractmethod
    def transform(self, data: Any) -> Any:
        """
        Transform data.
        
        Args:
            data: Input data
            
        Returns:
            Transformed data
        """
        pass
    
    def run(self, data: Any) -> Any:
        """
        Run transform step with logging.
        
        Args:
            data: Input data
            
        Returns:
            Transformed data
        """
        self.logger.info(f"Starting transform step: {self.__class__.__name__}")
        try:
            transformed_data = self.transform(data)
            self.logger.info(f"Transform step completed successfully: {self.__class__.__name__}")
            return transformed_data
        except Exception as e:
            self.logger.error(f"Transform step failed: {self.__class__.__name__} - {str(e)}")
            raise
