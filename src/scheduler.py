"""
Intelligent workload scheduler for energy-aware task allocation.
"""

import asyncio
from typing import List, Optional, Dict, Any
from datetime import datetime
from queue import PriorityQueue
import logging

from .config import SchedulerConfig, ComputeConfig
from .workload import WorkloadSubmission, WorkloadStatus, WorkloadPriority
from .power_manager import SolarPowerManager, PowerMode


class WorkloadScheduler:
    """
    Intelligent scheduler that manages workload execution based on:
    - Energy availability (solar and battery)
    - Workload priorities
    - Resource constraints
    - Network conditions
    """

    def __init__(
        self,
        config: SchedulerConfig,
        compute_config: ComputeConfig,
        power_manager: SolarPowerManager
    ):
        """
        Initialize workload scheduler.

        Args:
            config: Scheduler configuration.
            compute_config: Compute resource configuration.
            power_manager: Solar power manager instance.
        """
        self.config = config
        self.compute_config = compute_config
        self.power_manager = power_manager

        self.workload_queue: PriorityQueue = PriorityQueue(maxsize=config.max_queue_size)
        self.running_workloads: Dict[str, WorkloadSubmission] = {}
        self.completed_workloads: List[WorkloadSubmission] = []
        self.failed_workloads: List[WorkloadSubmission] = []

        self.available_cpu_cores = compute_config.cpu_cores
        self.available_memory_mb = compute_config.memory_mb

        self._scheduler_task: Optional[asyncio.Task] = None
        self._is_running = False

        self.logger = logging.getLogger(__name__)

    async def start(self) -> None:
        """Start the scheduler."""
        if self._is_running:
            return

        self._is_running = True
        self._scheduler_task = asyncio.create_task(self._scheduling_loop())
        self.logger.info("Workload scheduler started")

    async def stop(self) -> None:
        """Stop the scheduler."""
        if not self._is_running:
            return

        self._is_running = False
        if self._scheduler_task:
            self._scheduler_task.cancel()
            try:
                await self._scheduler_task
            except asyncio.CancelledError:
                pass

        self.logger.info("Workload scheduler stopped")

    def submit_workload(self, workload: WorkloadSubmission) -> bool:
        """
        Submit a workload for scheduling.

        Args:
            workload: Workload to schedule.

        Returns:
            True if submitted successfully, False otherwise.
        """
        if self.workload_queue.full():
            self.logger.warning(f"Queue full, cannot submit workload {workload.workload_id}")
            return False

        # Calculate priority score (negative because PriorityQueue is min-heap)
        priority_score = -workload.get_priority_score()

        workload.status = WorkloadStatus.QUEUED
        self.workload_queue.put((priority_score, datetime.now(), workload))

        self.logger.info(
            f"Workload {workload.workload_id} ({workload.name}) submitted with priority {workload.priority.name}"
        )
        return True

    async def _scheduling_loop(self) -> None:
        """Main scheduling loop."""
        while self._is_running:
            try:
                await self._schedule_iteration()
                await asyncio.sleep(self.config.scheduling_interval_seconds)
            except Exception as e:
                self.logger.error(f"Error in scheduling loop: {e}")
                await asyncio.sleep(5)

    async def _schedule_iteration(self) -> None:
        """Single iteration of scheduling."""
        # Update resource availability
        self._update_resource_availability()

        # Check if we can schedule more workloads
        if len(self.running_workloads) >= self.config.max_concurrent_tasks:
            return

        # Get power status
        power_status = self.power_manager.update_power_status()

        # Try to schedule workloads from queue
        pending_workloads = []

        while not self.workload_queue.empty():
            priority_score, submit_time, workload = self.workload_queue.get()

            # Check if workload can be scheduled
            if self._can_schedule_workload(workload, power_status.power_mode):
                # Allocate resources
                if self._allocate_resources(workload):
                    await self._start_workload(workload)
                else:
                    # Put back in queue if can't allocate
                    pending_workloads.append((priority_score, submit_time, workload))
            else:
                # Put back in queue
                pending_workloads.append((priority_score, submit_time, workload))

            # Stop if reached max concurrent tasks
            if len(self.running_workloads) >= self.config.max_concurrent_tasks:
                break

        # Put back pending workloads
        for item in pending_workloads:
            self.workload_queue.put(item)

        # Check running workloads for completion
        await self._check_running_workloads()

    def _can_schedule_workload(
        self,
        workload: WorkloadSubmission,
        power_mode: PowerMode
    ) -> bool:
        """
        Check if workload can be scheduled given current conditions.

        Args:
            workload: Workload to check.
            power_mode: Current power mode.

        Returns:
            True if can be scheduled, False otherwise.
        """
        # Check if resources are available
        if workload.resources.cpu_cores > self.available_cpu_cores:
            return False
        if workload.resources.memory_mb > self.available_memory_mb:
            return False

        # Energy-aware scheduling
        if self.config.enable_energy_aware_scheduling:
            # Estimate power consumption (rough estimate: 50W per core, 0.01W per MB RAM)
            estimated_power = (workload.resources.cpu_cores * 50) + (workload.resources.memory_mb * 0.01)

            # Check if power can be allocated
            if not self.power_manager.can_allocate_power(estimated_power):
                # In emergency mode, only critical workloads
                if power_mode == PowerMode.EMERGENCY:
                    return workload.priority == WorkloadPriority.CRITICAL
                # In minimal mode, only high priority and above
                elif power_mode == PowerMode.MINIMAL:
                    return workload.priority.value >= WorkloadPriority.HIGH.value
                # In conserve mode, only medium priority and above
                elif power_mode == PowerMode.CONSERVE:
                    return workload.priority.value >= WorkloadPriority.MEDIUM.value

            # Check battery requirements
            power_status = self.power_manager.update_power_status()
            if power_status.battery_charge_percent < workload.resources.min_battery_percent:
                return False

            # If workload prefers solar hours, check if solar is available
            if workload.prefer_solar_hours and not self.power_manager.is_peak_solar_time():
                # Only schedule during solar hours if preferred
                return False

        return True

    def _allocate_resources(self, workload: WorkloadSubmission) -> bool:
        """
        Allocate resources for workload.

        Args:
            workload: Workload to allocate resources for.

        Returns:
            True if allocated successfully, False otherwise.
        """
        # Check resources
        if workload.resources.cpu_cores > self.available_cpu_cores:
            return False
        if workload.resources.memory_mb > self.available_memory_mb:
            return False

        # Allocate power
        estimated_power = (workload.resources.cpu_cores * 50) + (workload.resources.memory_mb * 0.01)
        if not self.power_manager.allocate_power(workload.workload_id, estimated_power):
            return False

        # Allocate compute resources
        self.available_cpu_cores -= workload.resources.cpu_cores
        self.available_memory_mb -= workload.resources.memory_mb

        self.logger.info(
            f"Resources allocated for {workload.workload_id}: "
            f"{workload.resources.cpu_cores} cores, {workload.resources.memory_mb} MB"
        )

        return True

    def _release_resources(self, workload: WorkloadSubmission) -> None:
        """
        Release resources after workload completion.

        Args:
            workload: Workload to release resources for.
        """
        # Release compute resources
        self.available_cpu_cores += workload.resources.cpu_cores
        self.available_memory_mb += workload.resources.memory_mb

        # Release power
        estimated_power = (workload.resources.cpu_cores * 50) + (workload.resources.memory_mb * 0.01)
        self.power_manager.release_power(workload.workload_id, estimated_power)

        self.logger.info(f"Resources released for {workload.workload_id}")

    async def _start_workload(self, workload: WorkloadSubmission) -> None:
        """
        Start executing a workload.

        Args:
            workload: Workload to start.
        """
        workload.start_execution()
        self.running_workloads[workload.workload_id] = workload

        self.logger.info(
            f"Started workload {workload.workload_id} ({workload.name})"
        )

        # Create task to execute workload
        asyncio.create_task(self._execute_workload(workload))

    async def _execute_workload(self, workload: WorkloadSubmission) -> None:
        """
        Execute a workload.

        Args:
            workload: Workload to execute.
        """
        try:
            # If execution function is provided, call it
            if workload.execution_function:
                if asyncio.iscoroutinefunction(workload.execution_function):
                    result = await workload.execution_function()
                else:
                    result = workload.execution_function()
                workload.complete_execution(result)
            else:
                # Simulate execution
                await asyncio.sleep(min(workload.resources.estimated_duration_seconds, 60))
                workload.complete_execution({"status": "simulated"})

            self.completed_workloads.append(workload)
            self.logger.info(f"Workload {workload.workload_id} completed successfully")

        except Exception as e:
            workload.fail_execution(str(e))
            self.failed_workloads.append(workload)
            self.logger.error(f"Workload {workload.workload_id} failed: {e}")

            # Retry if possible
            if workload.retry_count < workload.max_retries:
                workload.retry_count += 1
                workload.status = WorkloadStatus.QUEUED
                self.submit_workload(workload)

    async def _check_running_workloads(self) -> None:
        """Check status of running workloads and clean up completed ones."""
        completed_ids = []

        for workload_id, workload in self.running_workloads.items():
            if workload.status in [
                WorkloadStatus.COMPLETED,
                WorkloadStatus.FAILED,
                WorkloadStatus.CANCELLED
            ]:
                completed_ids.append(workload_id)
                self._release_resources(workload)

        # Remove completed workloads
        for workload_id in completed_ids:
            del self.running_workloads[workload_id]

    def _update_resource_availability(self) -> None:
        """Update available resource calculations."""
        # Recalculate based on running workloads
        used_cpu = sum(w.resources.cpu_cores for w in self.running_workloads.values())
        used_memory = sum(w.resources.memory_mb for w in self.running_workloads.values())

        self.available_cpu_cores = self.compute_config.cpu_cores - used_cpu
        self.available_memory_mb = self.compute_config.memory_mb - used_memory

    def get_scheduler_status(self) -> Dict[str, Any]:
        """
        Get current scheduler status.

        Returns:
            Dictionary with scheduler metrics.
        """
        return {
            'is_running': self._is_running,
            'queued_workloads': self.workload_queue.qsize(),
            'running_workloads': len(self.running_workloads),
            'completed_workloads': len(self.completed_workloads),
            'failed_workloads': len(self.failed_workloads),
            'available_cpu_cores': self.available_cpu_cores,
            'available_memory_mb': self.available_memory_mb,
            'cpu_utilization_percent': (
                (self.compute_config.cpu_cores - self.available_cpu_cores) /
                self.compute_config.cpu_cores * 100
            ),
            'memory_utilization_percent': (
                (self.compute_config.memory_mb - self.available_memory_mb) /
                self.compute_config.memory_mb * 100
            ),
        }

    def get_workload_status(self, workload_id: str) -> Optional[WorkloadSubmission]:
        """
        Get status of a specific workload.

        Args:
            workload_id: ID of workload to check.

        Returns:
            WorkloadSubmission if found, None otherwise.
        """
        # Check running workloads
        if workload_id in self.running_workloads:
            return self.running_workloads[workload_id]

        # Check completed
        for workload in self.completed_workloads:
            if workload.workload_id == workload_id:
                return workload

        # Check failed
        for workload in self.failed_workloads:
            if workload.workload_id == workload_id:
                return workload

        return None
