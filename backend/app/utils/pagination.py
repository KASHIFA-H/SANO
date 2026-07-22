"""
SANO Pagination Utilities
Shared pagination helpers for repository queries.
"""

from dataclasses import dataclass


@dataclass
class PageResult:
    """Holds a paginated query result with metadata."""
    items: list
    total: int
    page: int
    page_size: int

    @property
    def total_pages(self) -> int:
        import math
        return math.ceil(self.total / self.page_size) if self.page_size > 0 else 0
