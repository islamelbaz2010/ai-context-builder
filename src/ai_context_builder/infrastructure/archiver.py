"""Archive adapter — creates context.zip for each project output."""

from __future__ import annotations

import logging
import zipfile
from pathlib import Path

logger = logging.getLogger(__name__)


class Archiver:
    """Creates ZIP archives of generated output directories."""

    def create_zip(self, source_dir: Path, output_path: Path) -> Path:
        """Zip all files inside *source_dir* into *output_path*.

        Returns the final path of the created archive.
        """
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for file_path in sorted(source_dir.rglob("*")):
                if file_path.is_file():
                    arcname = file_path.relative_to(source_dir)
                    try:
                        zf.write(file_path, arcname)
                    except OSError as exc:
                        logger.warning("Could not add %s to zip: %s", file_path, exc)

        size_kb = output_path.stat().st_size / 1024
        logger.debug("Created %s (%.1f KB)", output_path, size_kb)
        return output_path

    def create_multi_project_zip(
        self, ai_ready_dir: Path, output_path: Path
    ) -> Path:
        """Create a single mega-zip of the entire AI_READY directory."""
        return self.create_zip(ai_ready_dir, output_path)
