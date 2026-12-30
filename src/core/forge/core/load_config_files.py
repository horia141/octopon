"""Reading the config files into the environment."""

from pathlib import Path

import dotenv
from jupiter.framework.utils.find_up_the_dir_tree import find_up_the_dir_tree


def load_config_files(package: Path) -> None:
    """Read the config files of the program in a folder, or in one above it.

    What is set already wins over `Config.global` and `Config.project`, which is how a task or a
    deployment gives its own. `Config.project.secret` wins over everything, and need not be there.
    """
    project = find_up_the_dir_tree(package, "Config.project")
    dotenv.load_dotenv(find_up_the_dir_tree(package, "Config.global"))
    dotenv.load_dotenv(project)
    secret = project.with_name("Config.project.secret")
    if secret.exists():
        dotenv.load_dotenv(secret, override=True)
