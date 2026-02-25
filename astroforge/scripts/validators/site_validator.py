"""
Site configuration validator.

Python 3.14.2 features:
- Modern type hints (str | None)
- pathlib.Path for file operations
- F-string formatting
- Comprehensive docstrings
"""
import logging
from pathlib import Path

from pydantic import ValidationError

from src_py.config_models import SiteConfigModel

from .utils import Colors, load_yaml_file, print_pydantic_validation_errors

logger = logging.getLogger(__name__)


# ============================================================================
# Site Config Validation
# ============================================================================


def validate_site_config(site_config_path: str | Path) -> SiteConfigModel | None:
    """
    Validate site_config.yaml against the SiteConfigModel.

    Args:
        site_config_path: Path to the site_config.yaml file

    Returns:
        Validated SiteConfigModel instance, or None if validation fails
    """
    path = Path(site_config_path)

    logger.info(f"Validating Site Configuration: {Colors.BOLD}{path.name}{Colors.ENDC}")

    yaml_data = load_yaml_file(path)
    if yaml_data is None:
        return None

    try:
        site_config = SiteConfigModel.model_validate(yaml_data)
        logger.info(f"{Colors.GREEN}SUCCESS:{Colors.ENDC} site_config.yaml is structurally valid.")
        return site_config
    except ValidationError as e:
        print_pydantic_validation_errors(e, path.name)
        return None
