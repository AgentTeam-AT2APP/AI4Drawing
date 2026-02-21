"""
Base template abstract class for roadmap layout generation.
"""

from abc import ABC, abstractmethod
from extractors.schemas import Roadmap
from .layout_data import LayoutData


class BaseTemplate(ABC):
    """Abstract base class for roadmap templates."""

    def __init__(self, **config):
        """
        Initialize template with configuration.

        Args:
            **config: Template-specific configuration options
                     (margins, spacing, sizes, etc.)
        """
        self.config = config

    @abstractmethod
    def calculate_layout(self, roadmap: Roadmap) -> LayoutData:
        """
        Calculate visual layout from roadmap structure.

        Args:
            roadmap: Validated Roadmap object with stages and connections

        Returns:
            LayoutData with positioned boxes, labels, and connections

        Process:
            1. Calculate canvas size based on stages count
            2. Position stage boxes vertically
            3. Position column items (left/center/right)
            4. Calculate group (dashed box) boundaries
            5. Generate connection paths (arrows)
            6. Add text labels
        """
        pass

    def _get_config(self, key: str, default=None):
        """Get configuration value with fallback to default."""
        return self.config.get(key, default)
