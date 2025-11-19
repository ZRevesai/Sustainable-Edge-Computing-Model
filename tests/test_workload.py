"""
Tests for workload definitions and management.
"""

import pytest
from datetime import datetime

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.workload import (
    WorkloadSubmission,
    WorkloadPriority,
    WorkloadStatus,
    TaskType,
    ResourceRequirements,
    WorkloadMetadata
)


class TestWorkload:
    """Test suite for Workload classes."""

    def test_workload_creation(self):
        """Test basic workload creation."""
        workload = WorkloadSubmission(
            name="test_workload",
            task_type=TaskType.DATA_PROCESSING,
            priority=WorkloadPriority.HIGH
        )

        assert workload.name == "test_workload"
        assert workload.task_type == TaskType.DATA_PROCESSING
        assert workload.priority == WorkloadPriority.HIGH
        assert workload.status == WorkloadStatus.PENDING
        assert workload.workload_id is not None

    def test_workload_with_resources(self):
        """Test workload with resource requirements."""
        resources = ResourceRequirements(
            cpu_cores=4,
            memory_mb=2048,
            storage_mb=1000,
            estimated_duration_seconds=300
        )

        workload = WorkloadSubmission(
            name="test_workload",
            task_type=TaskType.CROP_ANALYSIS,
            priority=WorkloadPriority.HIGH,
            resources=resources
        )

        assert workload.resources.cpu_cores == 4
        assert workload.resources.memory_mb == 2048
        assert workload.resources.estimated_duration_seconds == 300

    def test_workload_with_metadata(self):
        """Test workload with metadata."""
        metadata = WorkloadMetadata(
            researcher_name="Dr. Jane Doe",
            institution="Test University",
            project_name="Test Project",
            description="Test description",
            tags=["test", "agriculture"]
        )

        workload = WorkloadSubmission(
            name="test_workload",
            task_type=TaskType.CROP_ANALYSIS,
            priority=WorkloadPriority.HIGH,
            metadata=metadata
        )

        assert workload.metadata.researcher_name == "Dr. Jane Doe"
        assert workload.metadata.institution == "Test University"
        assert len(workload.metadata.tags) == 2

    def test_priority_score(self):
        """Test priority score calculation."""
        high_workload = WorkloadSubmission(
            name="high_priority",
            task_type=TaskType.DATA_PROCESSING,
            priority=WorkloadPriority.HIGH
        )

        low_workload = WorkloadSubmission(
            name="low_priority",
            task_type=TaskType.DATA_PROCESSING,
            priority=WorkloadPriority.LOW
        )

        assert high_workload.get_priority_score() > low_workload.get_priority_score()

    def test_workload_lifecycle(self):
        """Test workload status transitions."""
        workload = WorkloadSubmission(
            name="test_workload",
            task_type=TaskType.DATA_PROCESSING,
            priority=WorkloadPriority.HIGH
        )

        # Start execution
        workload.start_execution()
        assert workload.status == WorkloadStatus.RUNNING
        assert workload.started_at is not None

        # Complete execution
        workload.complete_execution(result={"status": "success"})
        assert workload.status == WorkloadStatus.COMPLETED
        assert workload.completed_at is not None
        assert workload.result == {"status": "success"}

    def test_workload_failure(self):
        """Test workload failure handling."""
        workload = WorkloadSubmission(
            name="test_workload",
            task_type=TaskType.DATA_PROCESSING,
            priority=WorkloadPriority.HIGH
        )

        workload.start_execution()
        workload.fail_execution("Test error")

        assert workload.status == WorkloadStatus.FAILED
        assert workload.error == "Test error"

    def test_workload_pause_resume(self):
        """Test workload pause and resume."""
        workload = WorkloadSubmission(
            name="test_workload",
            task_type=TaskType.DATA_PROCESSING,
            priority=WorkloadPriority.HIGH,
            can_be_paused=True
        )

        workload.start_execution()

        # Pause
        success = workload.pause_execution()
        assert success == True
        assert workload.status == WorkloadStatus.PAUSED

        # Resume
        success = workload.resume_execution()
        assert success == True
        assert workload.status == WorkloadStatus.RUNNING

    def test_execution_time(self):
        """Test execution time calculation."""
        workload = WorkloadSubmission(
            name="test_workload",
            task_type=TaskType.DATA_PROCESSING,
            priority=WorkloadPriority.HIGH
        )

        workload.start_execution()
        import time
        time.sleep(0.1)  # Sleep for 100ms
        workload.complete_execution()

        exec_time = workload.get_execution_time_seconds()
        assert exec_time is not None
        assert exec_time >= 0.1

    def test_workload_to_dict(self):
        """Test workload serialization to dictionary."""
        workload = WorkloadSubmission(
            name="test_workload",
            task_type=TaskType.CROP_ANALYSIS,
            priority=WorkloadPriority.HIGH,
            resources=ResourceRequirements(cpu_cores=2, memory_mb=1024)
        )

        workload_dict = workload.to_dict()

        assert workload_dict['name'] == "test_workload"
        assert workload_dict['task_type'] == TaskType.CROP_ANALYSIS.value
        assert workload_dict['priority'] == WorkloadPriority.HIGH.name
        assert 'workload_id' in workload_dict
        assert 'resources' in workload_dict

    def test_invalid_resources(self):
        """Test validation of invalid resource requirements."""
        with pytest.raises(ValueError):
            ResourceRequirements(
                cpu_cores=-1,  # Invalid
                memory_mb=1024
            )

        with pytest.raises(ValueError):
            ResourceRequirements(
                cpu_cores=2,
                memory_mb=0,  # Invalid
                estimated_duration_seconds=0  # Invalid
            )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
