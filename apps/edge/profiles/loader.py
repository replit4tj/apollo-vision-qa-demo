"""Profile loader with hot-reload."""
import re
import hashlib
from pathlib import Path
from typing import Optional, Dict, List
import yaml
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from core.config import settings
from core.logging import get_logger

logger = get_logger(__name__)


class Profile:
    """Quality profile."""

    def __init__(self, data: dict):
        self.profile_id: str = data["profile_id"]
        self.sku_regex: str = data["sku_regex"]
        self.description: str = data.get("description", "")
        self.allowed_colors: List[str] = data["allowed_colors"]
        self.shapes: List[str] = data["shapes"]
        self.count_min: int = data["count_min"]
        self.count_max: int = data["count_max"]
        self.allow_zero: bool = data["allow_zero"]
        self.thresholds: dict = data["thresholds"]
        self._regex = re.compile(self.sku_regex)

    def matches_sku(self, sku: str) -> bool:
        """Check if SKU matches this profile."""
        return bool(self._regex.match(sku))


class ProfileLoader:
    """Profile loader with file watching."""

    def __init__(self, config_path: str):
        self.config_path = Path(config_path)
        self.profiles: Dict[str, Profile] = {}
        self._load()
        self._setup_watcher()

    def _load(self) -> None:
        """Load profiles from YAML."""
        try:
            with open(self.config_path, "r") as f:
                data = yaml.safe_load(f)

            self.profiles = {}
            for profile_data in data.get("profiles", []):
                profile = Profile(profile_data)
                self.profiles[profile.profile_id] = profile

            logger.info(
                "Profiles loaded",
                extra={"count": len(self.profiles), "path": str(self.config_path)}
            )
        except Exception as e:
            logger.error("Failed to load profiles", extra={"error": str(e)})
            raise

    def _setup_watcher(self) -> None:
        """Setup file watcher for hot-reload."""
        class ReloadHandler(FileSystemEventHandler):
            def __init__(self, loader):
                self.loader = loader

            def on_modified(self, event):
                if event.src_path == str(self.loader.config_path):
                    logger.info("Profile config changed, reloading...")
                    self.loader._load()

        observer = Observer()
        observer.schedule(
            ReloadHandler(self),
            str(self.config_path.parent),
            recursive=False
        )
        observer.start()

    def get_profile(self, profile_id: str) -> Optional[Profile]:
        """Get profile by ID."""
        return self.profiles.get(profile_id)

    def resolve_by_sku(self, sku: str) -> Optional[Profile]:
        """Resolve profile by SKU."""
        for profile in self.profiles.values():
            if profile.matches_sku(sku):
                return profile
        return None

    def list_profiles(self) -> List[Profile]:
        """List all profiles."""
        return list(self.profiles.values())

    def get_hash(self) -> str:
        """Get config file hash."""
        if self.config_path.exists():
            content = self.config_path.read_bytes()
            return hashlib.md5(content).hexdigest()
        return ""


# Global instance
profile_loader = ProfileLoader(settings.profiles_config_path)
