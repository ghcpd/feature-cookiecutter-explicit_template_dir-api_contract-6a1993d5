"""Functions for finding Cookiecutter templates and other components."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING, Any

from cookiecutter.exceptions import NonTemplatedInputDirException

if TYPE_CHECKING:
    from jinja2 import Environment

logger = logging.getLogger(__name__)


def find_template(
    repo_dir: Path | str,
    env: Environment,
    context: dict[str, Any] | None = None,
) -> Path:
    """Determine which child directory of ``repo_dir`` is the project template.

    If the context specifies a ``_template_dir`` key under ``cookiecutter``,
    that directory name is used directly instead of auto-discovering the
    template directory.

    When auto-discovering, directories are sorted alphabetically for
    deterministic behavior, and only actual directory entries are considered
    as valid template candidates.

    :param repo_dir: Local directory of newly cloned repo.
    :param env: Jinja2 environment with variable delimiters.
    :param context: Optional cookiecutter context dict. If provided and
        contains a ``_template_dir`` key, that value is used as the
        template directory name.
    :return: Path to project template, preserving whether ``repo_dir`` was
        provided as relative or absolute.
    """
    repo_path = Path(repo_dir)
    logger.debug('Searching %s for the project template.', repo_path)

    # Check for explicit template directory specification in context
    if context:
        template_dir_name = context.get('cookiecutter', {}).get('_template_dir')
        if template_dir_name:
            explicit_path = repo_path / template_dir_name
            if explicit_path.is_dir():
                logger.debug(
                    'Using explicitly specified template directory: %s',
                    explicit_path,
                )
                return explicit_path
            logger.warning(
                'Specified _template_dir %r not found in %s, '
                'falling back to auto-discovery.',
                template_dir_name,
                repo_path,
            )

    # Auto-discover template directory with deterministic sorted iteration
    candidates = []
    for entry in sorted(repo_path.iterdir()):
        if not entry.is_dir():
            continue
        name = entry.name
        if (
            'cookiecutter' in name
            and env.variable_start_string in name
            and env.variable_end_string in name
        ):
            candidates.append(entry)

    if not candidates:
        raise NonTemplatedInputDirException

    if len(candidates) > 1:
        logger.warning(
            'Multiple template directories found in %s: %s. Using %s.',
            repo_path,
            [c.name for c in candidates],
            candidates[0].name,
        )

    project_template = candidates[0]
    logger.debug('The project template appears to be %s', project_template)
    return project_template
