#!/usr/bin/env python3
"""Service layer for MODEL Compiler operations.

This module provides async job management, background compilation, and
validation services for the MODEL Compiler API.

Services:
    ModelCompilerService: Main service class for compilation and validation

Architecture:
    FastAPI Route → ModelCompilerService → ModelCompiler/ModelValidator → MODEL Files

Example:
    >>> from pathlib import Path
    >>> from editor.backend.services.model_compiler_service import ModelCompilerService
    >>> service = ModelCompilerService()
    >>> job_id = await service.compile_async(
    ...     config_dir=Path("config/tejl-agency"),
    ...     output_format="msgpack"
    ... )
"""

import sys
from pathlib import Path

# Add src_py to path for imports (must be before other imports)
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "src_py"))

import asyncio  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import uuid  # noqa: E402
from datetime import UTC, datetime, timedelta  # noqa: E402
from typing import Any, Literal  # noqa: E402

import msgpack  # noqa: E402

from src_py.model_builder.compiler import CompilationResult, ModelCompiler  # noqa: E402
from src_py.model_builder.model_schema import WebsiteModel  # noqa: E402
from src_py.model_builder.validators import ModelValidator  # noqa: E402

logger = logging.getLogger(__name__)


# =============================================================================
# JOB METADATA MODELS
# =============================================================================


class JobMetadata:
    """Metadata for a compilation or validation job.

    Attributes:
        job_id: Unique job identifier
        job_type: Type of job (compile/validate)
        status: Current status (queued/running/completed/failed)
        progress: Progress percentage (0.0 to 1.0)
        message: Human-readable status message
        current_step: Description of current step
        created_at: ISO timestamp when job was created
        updated_at: ISO timestamp when job was last updated
        config_dir: Config directory (for compile jobs)
        output_format: Output format (for compile jobs)
        model_path: Path to MODEL file (for validate jobs)
        error: Error message if failed
        stats: Compilation/validation statistics
    """

    def __init__(
        self,
        job_id: str,
        job_type: Literal["compile", "validate"],
        config_dir: str | None = None,
        output_format: Literal["json", "msgpack"] | None = None,
        model_path: str | None = None,
        incremental: bool = False,
    ) -> None:
        """Initialize job metadata.

        Args:
            job_id: Unique job identifier
            job_type: Type of job (compile/validate)
            config_dir: Config directory (for compile jobs)
            output_format: Output format (for compile jobs)
            model_path: Path to MODEL file (for validate jobs)
            incremental: Whether to use incremental compilation
        """
        self.job_id = job_id
        self.job_type = job_type
        self.status: Literal["queued", "running", "completed", "failed"] = "queued"
        self.progress = 0.0
        self.message = "Job queued"
        self.current_step: str | None = None
        self.created_at = datetime.now(UTC).isoformat()
        self.updated_at = datetime.now(UTC).isoformat()
        self.config_dir = config_dir
        self.output_format = output_format
        self.model_path = model_path
        self.incremental = incremental
        self.error: str | None = None
        self.stats: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert metadata to dictionary for JSON serialization.

        Returns:
            Dictionary representation of job metadata
        """
        return {
            "job_id": self.job_id,
            "job_type": self.job_type,
            "status": self.status,
            "progress": self.progress,
            "message": self.message,
            "current_step": self.current_step,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "config_dir": self.config_dir,
            "output_format": self.output_format,
            "model_path": self.model_path,
            "incremental": self.incremental,
            "error": self.error,
            "stats": self.stats,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "JobMetadata":
        """Load metadata from dictionary.

        Args:
            data: Dictionary containing job metadata

        Returns:
            JobMetadata instance
        """
        job = cls(
            job_id=data["job_id"],
            job_type=data["job_type"],
            config_dir=data.get("config_dir"),
            output_format=data.get("output_format"),
            model_path=data.get("model_path"),
            incremental=data.get("incremental", False),
        )
        job.status = data["status"]
        job.progress = data["progress"]
        job.message = data["message"]
        job.current_step = data.get("current_step")
        job.created_at = data["created_at"]
        job.updated_at = data["updated_at"]
        job.error = data.get("error")
        job.stats = data.get("stats")
        return job


# =============================================================================
# MODEL COMPILER SERVICE
# =============================================================================


class ModelCompilerService:
    """Service for managing MODEL compilation and validation jobs.

    Provides async job management, background task execution, progress tracking,
    and file storage for compiled MODELs.

    Attributes:
        jobs_dir: Directory for job metadata and output files
        active_jobs: Map of job_id → asyncio.Task for running jobs
        max_concurrent_jobs: Maximum number of concurrent jobs

    Example:
        >>> service = ModelCompilerService()
        >>> job_id = await service.compile_async(
        ...     config_dir=Path("config/tejl-agency"),
        ...     output_format="msgpack"
        ... )
        >>> status = service.get_status(job_id)
        >>> status["status"]
        'running'
    """

    def __init__(self, jobs_dir: Path | None = None, max_concurrent_jobs: int = 10) -> None:
        """Initialize MODEL Compiler service.

        Args:
            jobs_dir: Directory for job storage (default: .astroforge/compilation-jobs/)
            max_concurrent_jobs: Maximum number of concurrent jobs
        """
        if jobs_dir is None:
            jobs_dir = Path.cwd() / ".astroforge" / "compilation-jobs"

        self.jobs_dir = jobs_dir
        self.jobs_dir.mkdir(parents=True, exist_ok=True)

        self.active_jobs: dict[str, asyncio.Task[None]] = {}
        self.max_concurrent_jobs = max_concurrent_jobs

        logger.info(f"ModelCompilerService initialized: jobs_dir={jobs_dir}")

    async def compile_async(
        self,
        config_dir: Path,
        output_format: Literal["json", "msgpack"] = "msgpack",
        incremental: bool = False,
    ) -> str:
        """Start async compilation job and return job_id.

        Args:
            config_dir: Path to config directory (e.g., Path("config/tejl-agency"))
            output_format: Output format - "msgpack" (production) or "json" (debugging)
            incremental: Whether to use incremental compilation with caching

        Returns:
            Unique job identifier

        Raises:
            RuntimeError: If too many concurrent jobs

        Example:
            >>> job_id = await service.compile_async(
            ...     config_dir=Path("config/tejl-agency"),
            ...     output_format="msgpack",
            ...     incremental=True
            ... )
            >>> job_id
            'abc123-def456-...'
        """
        # Check concurrent job limit
        if len(self.active_jobs) >= self.max_concurrent_jobs:
            raise RuntimeError(
                f"Too many concurrent jobs ({len(self.active_jobs)}/{self.max_concurrent_jobs})"
            )

        # Generate unique job ID
        job_id = str(uuid.uuid4())

        # Create job metadata
        job_meta = JobMetadata(
            job_id=job_id,
            job_type="compile",
            config_dir=str(config_dir),
            output_format=output_format,
            incremental=incremental,
        )

        # Save job metadata
        self._save_job_metadata(job_meta)

        # Start background task
        task = asyncio.create_task(
            self._run_compilation(job_id, config_dir, output_format, incremental)
        )
        self.active_jobs[job_id] = task

        # Add callback to remove from active jobs when done
        task.add_done_callback(lambda t: self.active_jobs.pop(job_id, None))

        logger.info(
            f"Compilation job started: job_id={job_id}, config_dir={config_dir}, "
            f"format={output_format}, incremental={incremental}"
        )

        return job_id

    async def validate_async(self, model_path: Path) -> str:
        """Start async validation job and return job_id.

        Args:
            model_path: Path to MODEL file (.model.msgpack or .model.json)

        Returns:
            Unique job identifier

        Raises:
            RuntimeError: If too many concurrent jobs
            FileNotFoundError: If MODEL file doesn't exist

        Example:
            >>> job_id = await service.validate_async(
            ...     model_path=Path("output/tejl-agency.model.msgpack")
            ... )
        """
        # Check file exists
        if not model_path.exists():
            raise FileNotFoundError(f"MODEL file not found: {model_path}")

        # Check concurrent job limit
        if len(self.active_jobs) >= self.max_concurrent_jobs:
            raise RuntimeError(
                f"Too many concurrent jobs ({len(self.active_jobs)}/{self.max_concurrent_jobs})"
            )

        # Generate unique job ID
        job_id = f"val-{uuid.uuid4()}"

        # Create job metadata
        job_meta = JobMetadata(job_id=job_id, job_type="validate", model_path=str(model_path))

        # Save job metadata
        self._save_job_metadata(job_meta)

        # Start background task
        task = asyncio.create_task(self._run_validation(job_id, model_path))
        self.active_jobs[job_id] = task

        # Add callback to remove from active jobs when done
        task.add_done_callback(lambda t: self.active_jobs.pop(job_id, None))

        logger.info(f"Validation job started: job_id={job_id}, model_path={model_path}")

        return job_id

    async def _run_compilation(
        self,
        job_id: str,
        config_dir: Path,
        output_format: Literal["json", "msgpack"],
        incremental: bool,
    ) -> None:
        """Background task for MODEL compilation.

        Args:
            job_id: Unique job identifier
            config_dir: Path to config directory
            output_format: Output format (json/msgpack)
            incremental: Whether to use incremental compilation
        """
        try:
            # Update status to running
            self._update_job_status(job_id, "running", 0.1, "Initializing compiler...")

            # Initialize compiler
            compiler = ModelCompiler(config_dir=config_dir)

            # Update progress
            self._update_job_status(job_id, "running", 0.2, "Loading configs...")

            # Determine output path
            output_ext = "msgpack" if output_format == "msgpack" else "json"
            output_path = self.jobs_dir / f"{job_id}.model.{output_ext}"

            # Update progress
            self._update_job_status(job_id, "running", 0.3, "Compiling MODEL...")

            # Run compilation (sync operation in executor to not block event loop)
            loop = asyncio.get_event_loop()
            if incremental:
                result: CompilationResult = await loop.run_in_executor(
                    None, compiler.compile_incremental, output_path, output_format
                )
            else:
                result = await loop.run_in_executor(
                    None, compiler.compile, output_path, output_format
                )

            if result.success:
                # Update status to completed
                self._update_job_status(
                    job_id, "completed", 1.0, "Compilation complete", stats=result.stats
                )
                logger.info(f"Compilation job completed: {job_id}")
            else:
                # Compilation failed
                error_msg = "; ".join(result.errors) if result.errors else "Unknown error"
                self._update_job_status(job_id, "failed", 0.0, error_msg)
                logger.error(f"Compilation job failed: {job_id} - {error_msg}")

        except Exception as e:
            logger.exception(f"Compilation job {job_id} failed with exception")
            self._update_job_status(job_id, "failed", 0.0, f"Compilation failed: {e!s}")

    async def _run_validation(self, job_id: str, model_path: Path) -> None:
        """Background task for MODEL validation.

        Args:
            job_id: Unique job identifier
            model_path: Path to MODEL file
        """
        try:
            # Update status to running
            self._update_job_status(job_id, "running", 0.1, "Loading MODEL...")

            # Load MODEL
            loop = asyncio.get_event_loop()
            model = await loop.run_in_executor(None, self._load_model, model_path)

            # Update progress
            self._update_job_status(job_id, "running", 0.5, "Running validators...")

            # Run validation
            validator = ModelValidator(model)
            report = await loop.run_in_executor(None, validator.validate)

            # Convert report to dict
            report_dict = report.to_dict()

            # Update status to completed
            self._update_job_status(
                job_id, "completed", 1.0, "Validation complete", stats=report_dict
            )
            logger.info(f"Validation job completed: {job_id}")

        except Exception as e:
            logger.exception(f"Validation job {job_id} failed with exception")
            self._update_job_status(job_id, "failed", 0.0, f"Validation failed: {e!s}")

    def _load_model(self, model_path: Path) -> WebsiteModel:
        """Load MODEL from file (sync operation).

        Args:
            model_path: Path to MODEL file

        Returns:
            Loaded WebsiteModel

        Raises:
            ValueError: If MODEL format is unknown or invalid
        """
        if model_path.suffix == ".msgpack":
            # Load MessagePack
            with open(model_path, "rb") as f:
                data = msgpack.unpackb(f.read(), raw=False)
            return WebsiteModel.model_validate(data)
        elif model_path.suffix == ".json":
            # Load JSON
            return WebsiteModel.model_validate_json(model_path.read_text(encoding="utf-8"))
        else:
            raise ValueError(f"Unknown MODEL format: {model_path.suffix}")

    def get_status(self, job_id: str) -> dict[str, Any]:
        """Get compilation or validation job status.

        Args:
            job_id: Unique job identifier

        Returns:
            Dictionary with job status and metadata

        Raises:
            FileNotFoundError: If job not found

        Example:
            >>> status = service.get_status("abc123-def456")
            >>> status["status"]
            'completed'
            >>> status["progress"]
            1.0
        """
        job_meta = self._load_job_metadata(job_id)
        return job_meta.to_dict()

    def get_model_file(self, job_id: str) -> Path:
        """Get path to compiled MODEL file.

        Args:
            job_id: Unique job identifier

        Returns:
            Path to MODEL file

        Raises:
            FileNotFoundError: If job or MODEL file not found
            RuntimeError: If job not completed yet

        Example:
            >>> model_path = service.get_model_file("abc123-def456")
            >>> model_path.exists()
            True
        """
        # Load job metadata
        job_meta = self._load_job_metadata(job_id)

        # Check job is completed
        if job_meta.status != "completed":
            raise RuntimeError(f"Job not completed yet: {job_meta.status}")

        # Check for msgpack first, then json
        for ext in ["msgpack", "json"]:
            model_path = self.jobs_dir / f"{job_id}.model.{ext}"
            if model_path.exists():
                return model_path

        raise FileNotFoundError(f"MODEL file not found for job: {job_id}")

    def get_validation_report(self, job_id: str) -> dict[str, Any]:
        """Get validation report for completed validation job.

        Args:
            job_id: Unique job identifier

        Returns:
            Validation report as dictionary

        Raises:
            FileNotFoundError: If job not found
            RuntimeError: If job not completed yet

        Example:
            >>> report = service.get_validation_report("val-abc123")
            >>> report["success"]
            True
            >>> report["total_issues"]
            5
        """
        # Load job metadata
        job_meta = self._load_job_metadata(job_id)

        # Check job type
        if job_meta.job_type != "validate":
            raise ValueError(f"Job is not a validation job: {job_id}")

        # Check job is completed
        if job_meta.status != "completed":
            raise RuntimeError(f"Job not completed yet: {job_meta.status}")

        # Return stats (which contains the validation report)
        if job_meta.stats is None:
            raise RuntimeError(f"No validation report available for job: {job_id}")

        return job_meta.stats

    async def cleanup_old_jobs(self, days: int = 7) -> int:
        """Remove jobs older than specified days.

        Args:
            days: Age threshold in days (default: 7)

        Returns:
            Number of jobs removed

        Example:
            >>> removed = await service.cleanup_old_jobs(days=7)
            >>> print(f"Removed {removed} old jobs")
        """
        cutoff = datetime.now(UTC) - timedelta(days=days)
        removed = 0

        for job_file in self.jobs_dir.glob("*.json"):
            try:
                # Load job metadata
                with open(job_file, encoding="utf-8") as f:
                    job_data = json.load(f)

                created_at = datetime.fromisoformat(job_data["created_at"])

                if created_at < cutoff:
                    job_id = job_data["job_id"]

                    # Remove job metadata
                    job_file.unlink()

                    # Remove MODEL file
                    for ext in ["msgpack", "json"]:
                        model_file = self.jobs_dir / f"{job_id}.model.{ext}"
                        if model_file.exists():
                            model_file.unlink()

                    removed += 1
                    logger.info(f"Removed old job: {job_id}")

            except Exception as e:
                logger.warning(f"Error removing job {job_file}: {e}")
                continue

        logger.info(f"Cleanup complete: removed {removed} jobs older than {days} days")
        return removed

    def _save_job_metadata(self, job_meta: JobMetadata) -> None:
        """Save job metadata to disk.

        Args:
            job_meta: JobMetadata to save
        """
        job_path = self.jobs_dir / f"{job_meta.job_id}.json"
        job_meta.updated_at = datetime.now(UTC).isoformat()

        with open(job_path, "w", encoding="utf-8") as f:
            json.dump(job_meta.to_dict(), f, indent=2)
            f.flush()  # Ensure immediate write to disk

    def _load_job_metadata(self, job_id: str) -> JobMetadata:
        """Load job metadata from disk.

        Args:
            job_id: Unique job identifier

        Returns:
            JobMetadata instance

        Raises:
            FileNotFoundError: If job not found
        """
        job_path = self.jobs_dir / f"{job_id}.json"

        if not job_path.exists():
            raise FileNotFoundError(f"Job not found: {job_id}")

        with open(job_path, encoding="utf-8") as f:
            job_data = json.load(f)

        return JobMetadata.from_dict(job_data)

    def _update_job_status(
        self,
        job_id: str,
        status: Literal["queued", "running", "completed", "failed"],
        progress: float,
        message: str,
        current_step: str | None = None,
        stats: dict[str, Any] | None = None,
    ) -> None:
        """Update job metadata.

        Args:
            job_id: Unique job identifier
            status: New status
            progress: Progress percentage (0.0 to 1.0)
            message: Status message
            current_step: Description of current step
            stats: Statistics (for completed jobs)
        """
        try:
            job_meta = self._load_job_metadata(job_id)
            job_meta.status = status
            job_meta.progress = progress
            job_meta.message = message
            job_meta.current_step = current_step

            if status == "failed":
                job_meta.error = message
            elif status == "completed" and stats:
                job_meta.stats = stats

            self._save_job_metadata(job_meta)

        except Exception as e:
            logger.error(f"Failed to update job status for {job_id}: {e}")
