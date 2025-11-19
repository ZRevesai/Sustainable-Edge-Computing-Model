"""
Workload definitions and management for the edge computing system.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, Callable
from datetime import datetime
import uuid


class WorkloadPriority(Enum):
    """Priority levels for workloads."""
    CRITICAL = 4
    HIGH = 3
    MEDIUM = 2
    LOW = 1


class WorkloadStatus(Enum):
    """Status of a workload."""
    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


class TaskType(Enum):
    """Types of computational tasks."""
    DATA_PROCESSING = "data_processing"
    CROP_ANALYSIS = "crop_analysis"
    CLIMATE_MODELING = "climate_modeling"
    DISEASE_SURVEILLANCE = "disease_surveillance"
    SOIL_ANALYSIS = "soil_analysis"
    WEATHER_PREDICTION = "weather_prediction"
    IMAGE_PROCESSING = "image_processing"
    STATISTICAL_ANALYSIS = "statistical_analysis"
    MACHINE_LEARNING = "machine_learning"
    DATA_AGGREGATION = "data_aggregation"


@dataclass
class ResourceRequirements:
    """Resource requirements for a workload."""
    cpu_cores: int = 1
    memory_mb: int = 512
    storage_mb: int = 100
    estimated_duration_seconds: int = 600
    network_bandwidth_mbps: float = 1.0
    requires_gpu: bool = False
    min_battery_percent: float = 30.0


@dataclass
class WorkloadMetadata:
    """Metadata for a workload."""
    researcher_name: Optional[str] = None
    institution: Optional[str] = None
    project_name: Optional[str] = None
    tags: list[str] = field(default_factory=list)
    description: Optional[str] = None
    custom_data: Dict[str, Any] = field(default_factory=dict)


@dataclass
class WorkloadSubmission:
    """
    Represents a computational workload to be executed on the edge node.
    """
    name: str
    task_type: TaskType
    priority: WorkloadPriority
    resources: ResourceRequirements = field(default_factory=ResourceRequirements)
    metadata: WorkloadMetadata = field(default_factory=WorkloadMetadata)

    # Internal fields
    workload_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    status: WorkloadStatus = WorkloadStatus.PENDING
    submitted_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    # Execution details
    execution_function: Optional[Callable] = None
    result: Optional[Any] = None
    error: Optional[str] = None

    # Scheduling details
    can_be_paused: bool = True
    can_be_preempted: bool = True
    max_retries: int = 3
    retry_count: int = 0

    # Energy awareness
    prefer_solar_hours: bool = True
    min_solar_power_watts: float = 0.0

    def __post_init__(self):
        """Validate workload after initialization."""
        if self.resources.estimated_duration_seconds <= 0:
            raise ValueError("Estimated duration must be positive")
        if self.resources.cpu_cores <= 0:
            raise ValueError("CPU cores must be positive")
        if self.resources.memory_mb <= 0:
            raise ValueError("Memory must be positive")

    def get_priority_score(self) -> float:
        """
        Calculate priority score for scheduling.

        Returns:
            Float score representing workload priority.
        """
        base_score = self.priority.value

        # Adjust based on wait time
        if self.submitted_at:
            wait_time_hours = (datetime.now() - self.submitted_at).total_seconds() / 3600
            # Increase priority slightly for longer wait times
            base_score += min(wait_time_hours * 0.1, 1.0)

        # Adjust based on retry count
        if self.retry_count > 0:
            base_score += self.retry_count * 0.2

        return base_score

    def start_execution(self) -> None:
        """Mark workload as started."""
        self.status = WorkloadStatus.RUNNING
        self.started_at = datetime.now()

    def complete_execution(self, result: Any = None) -> None:
        """Mark workload as completed."""
        self.status = WorkloadStatus.COMPLETED
        self.completed_at = datetime.now()
        self.result = result

    def fail_execution(self, error: str) -> None:
        """Mark workload as failed."""
        self.status = WorkloadStatus.FAILED
        self.completed_at = datetime.now()
        self.error = error

    def pause_execution(self) -> bool:
        """
        Pause workload execution.

        Returns:
            True if successfully paused, False otherwise.
        """
        if not self.can_be_paused:
            return False

        if self.status == WorkloadStatus.RUNNING:
            self.status = WorkloadStatus.PAUSED
            return True

        return False

    def resume_execution(self) -> bool:
        """
        Resume workload execution.

        Returns:
            True if successfully resumed, False otherwise.
        """
        if self.status == WorkloadStatus.PAUSED:
            self.status = WorkloadStatus.RUNNING
            return True

        return False

    def cancel_execution(self) -> None:
        """Cancel workload execution."""
        self.status = WorkloadStatus.CANCELLED
        self.completed_at = datetime.now()

    def get_execution_time_seconds(self) -> Optional[float]:
        """
        Get total execution time in seconds.

        Returns:
            Execution time in seconds, or None if not completed.
        """
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None

    def to_dict(self) -> Dict[str, Any]:
        """Convert workload to dictionary."""
        return {
            'workload_id': self.workload_id,
            'name': self.name,
            'task_type': self.task_type.value,
            'priority': self.priority.name,
            'status': self.status.value,
            'submitted_at': self.submitted_at.isoformat() if self.submitted_at else None,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'resources': {
                'cpu_cores': self.resources.cpu_cores,
                'memory_mb': self.resources.memory_mb,
                'storage_mb': self.resources.storage_mb,
                'estimated_duration_seconds': self.resources.estimated_duration_seconds,
            },
            'metadata': {
                'researcher_name': self.metadata.researcher_name,
                'institution': self.metadata.institution,
                'project_name': self.metadata.project_name,
                'tags': self.metadata.tags,
                'description': self.metadata.description,
            }
        }
