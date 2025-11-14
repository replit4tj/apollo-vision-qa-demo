"""Test profile loading and resolution."""
import pytest
from pathlib import Path
import tempfile
import yaml

from profiles.loader import Profile, ProfileLoader


@pytest.fixture
def test_profile_config():
    """Create a test profile config."""
    config = {
        "profiles": [
            {
                "profile_id": "test_yellow",
                "sku_regex": "^215/60R16.*",
                "description": "Test yellow dot",
                "allowed_colors": ["yellow"],
                "shapes": ["dot"],
                "count_min": 1,
                "count_max": 1,
                "allow_zero": False,
                "thresholds": {
                    "dot": {
                        "fill_min": 0.85,
                        "circularity_min": 0.80,
                    }
                }
            }
        ]
    }

    # Create temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        yaml.dump(config, f)
        return Path(f.name)


def test_profile_creation():
    """Test profile creation."""
    data = {
        "profile_id": "test",
        "sku_regex": "^215.*",
        "description": "Test",
        "allowed_colors": ["yellow"],
        "shapes": ["dot"],
        "count_min": 1,
        "count_max": 1,
        "allow_zero": False,
        "thresholds": {}
    }

    profile = Profile(data)
    assert profile.profile_id == "test"
    assert profile.matches_sku("215/60R16")
    assert not profile.matches_sku("225/55R17")


def test_profile_loader(test_profile_config):
    """Test profile loader."""
    loader = ProfileLoader(str(test_profile_config))

    assert len(loader.profiles) == 1
    assert "test_yellow" in loader.profiles

    profile = loader.get_profile("test_yellow")
    assert profile is not None
    assert profile.profile_id == "test_yellow"


def test_profile_resolver(test_profile_config):
    """Test SKU resolution."""
    loader = ProfileLoader(str(test_profile_config))

    profile = loader.resolve_by_sku("215/60R16 XL")
    assert profile is not None
    assert profile.profile_id == "test_yellow"

    profile = loader.resolve_by_sku("225/55R17")
    assert profile is None


def test_profile_hash(test_profile_config):
    """Test config hash."""
    loader = ProfileLoader(str(test_profile_config))
    hash1 = loader.get_hash()
    assert len(hash1) > 0

    # Should be consistent
    hash2 = loader.get_hash()
    assert hash1 == hash2
