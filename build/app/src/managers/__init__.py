"""
Managers package for data source connections.
"""

from .s3_manager import S3Manager
from .clickhouse_manager import ClickHouseManager
from .greenplum_manager import GreenplumManager

# Singleton instances
s3_manager = S3Manager()
ch_manager = ClickHouseManager()
gp_manager = GreenplumManager()

__all__ = [
    'S3Manager', 
    'ClickHouseManager', 
    'GreenplumManager',
    's3_manager',
    'ch_manager',
    'gp_manager'
]
