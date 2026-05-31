"""
Indexing queue service for background document processing.

Placeholder for queue implementation - will be implemented in future tasks.
"""

import logging
from functools import lru_cache

logger = logging.getLogger(__name__)


class IndexingQueue:
    """Background indexing queue service."""
    
    async def start(self) -> None:
        """Start queue workers."""
        logger.info("Indexing queue start placeholder - to be implemented")
        pass
    
    async def stop(self) -> None:
        """Stop queue workers."""
        logger.info("Indexing queue stop placeholder - to be implemented")
        pass


@lru_cache()
def get_indexing_queue() -> IndexingQueue:
    """Get cached indexing queue instance."""
    return IndexingQueue()
