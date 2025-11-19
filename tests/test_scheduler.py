"""
Tests for intelligent workload scheduler.
"""

import pytest
import asyncio

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.scheduler import WorkloadScheduler
from src.workload import (
    WorkloadSubmission,
    WorkloadPriority,
    WorkloadStatus,
    TaskType,
    ResourceRequirements
)
from src.power_manager import SolarPowerManager
from src.config import SchedulerConfig, ComputeConfig, EnergyConfig


class TestWorkloadScheduler:
    """Test suite for WorkloadScheduler."""

    @pytest.fixture
    def scheduler(self):
        """Create a scheduler instance for testing."""
        scheduler_config = SchedulerConfig(
            max_concurrent_tasks=3,
            scheduling_interval_seconds=1
        )
        compute_config = ComputeConfig(
            cpu_cores=8,
            memory_mb=16384
        )
        power_manager = SolarPowerManager(EnergyConfig())

        return WorkloadScheduler(
            scheduler_config,
            compute_config,
            power_manager
        )

    def test_initialization(self, scheduler):
        """Test scheduler initialization."""
        assert scheduler.config is not None
        assert scheduler.available_cpu_cores == 8
        assert scheduler.available_memory_mb == 16384

    def test_submit_workload(self, scheduler):
        """Test workload submission."""
        workload = WorkloadSubmission(
            name="test_workload",
            task_type=TaskType.DATA_PROCESSING,
            priority=WorkloadPriority.HIGH,
            resources=ResourceRequirements(
                cpu_cores=2,
                memory_mb=1024
            )
        )

        success = scheduler.submit_workload(workload)
        assert success == True
        assert workload.status == WorkloadStatus.QUEUED

    def test_queue_full(self, scheduler):
        """Test behavior when queue is full."""
        # Fill the queue
        for i in range(scheduler.config.max_queue_size):
            workload = WorkloadSubmission(
                name=f"workload_{i}",
                task_type=TaskType.DATA_PROCESSING,
                priority=WorkloadPriority.LOW,
                resources=ResourceRequirements(cpu_cores=1, memory_mb=512)
            )
            scheduler.submit_workload(workload)

        # Try to submit one more
        overflow_workload = WorkloadSubmission(
            name="overflow",
            task_type=TaskType.DATA_PROCESSING,
            priority=WorkloadPriority.HIGH,
            resources=ResourceRequirements(cpu_cores=1, memory_mb=512)
        )

        success = scheduler.submit_workload(overflow_workload)
        assert success == False

    @pytest.mark.asyncio
    async def test_scheduler_start_stop(self, scheduler):
        """Test scheduler start and stop."""
        await scheduler.start()
        assert scheduler._is_running == True

        await scheduler.stop()
        assert scheduler._is_running == False

    def test_get_scheduler_status(self, scheduler):
        """Test scheduler status retrieval."""
        status = scheduler.get_scheduler_status()

        assert 'is_running' in status
        assert 'queued_workloads' in status
        assert 'running_workloads' in status
        assert 'completed_workloads' in status
        assert 'available_cpu_cores' in status
        assert 'available_memory_mb' in status

    def test_resource_allocation(self, scheduler):
        """Test resource allocation logic."""
        workload = WorkloadSubmission(
            name="test_workload",
            task_type=TaskType.DATA_PROCESSING,
            priority=WorkloadPriority.HIGH,
            resources=ResourceRequirements(
                cpu_cores=4,
                memory_mb=2048
            )
        )

        # Should be able to allocate
        can_allocate = scheduler._allocate_resources(workload)
        assert can_allocate == True

        # Resources should be reduced
        assert scheduler.available_cpu_cores == 4
        assert scheduler.available_memory_mb == 14336

        # Release resources
        scheduler._release_resources(workload)
        assert scheduler.available_cpu_cores == 8
        assert scheduler.available_memory_mb == 16384


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
