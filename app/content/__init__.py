"""
Content module - loads messages and button configurations from YAML.
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml


class ContentLoader:
    """Loads and manages bot content from YAML configuration."""
    
    _instance: Optional["ContentLoader"] = None
    _content: Dict[str, Any] = {}
    
    def __new__(cls) -> "ContentLoader":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_content()
        return cls._instance
    
    def _load_content(self) -> None:
        """Load content from YAML file."""
        content_path = Path(__file__).parent / "content.yaml"
        with open(content_path, "r", encoding="utf-8") as f:
            self._content = yaml.safe_load(f)
    
    def get(self, *keys: str, default: Any = None) -> Any:
        """
        Get nested content by keys.
        
        Example:
            content.get("welcome", "message_1", "text")
        """
        result = self._content
        for key in keys:
            if isinstance(result, dict):
                result = result.get(key)
            else:
                return default
            if result is None:
                return default
        return result
    
    def resolve_url(self, url_or_env: str) -> str:
        """
        Resolve URL - if it starts with env var name, get from environment.
        
        Looks for 'url' or 'url_env' in button config.
        """
        if url_or_env.startswith("http"):
            return url_or_env
        # Try to get from environment
        return os.getenv(url_or_env, url_or_env)
    
    def format_text(self, *keys: str, **kwargs: Any) -> str:
        """Get text and format with provided kwargs."""
        text = self.get(*keys)
        if text and kwargs:
            return text.format(**kwargs)
        return text or ""


# Singleton instance
content = ContentLoader()

