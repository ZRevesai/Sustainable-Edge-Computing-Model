"""
Main edge computing node implementation.

This module brings together all components to create a complete
sustainable edge computing system.
"""

import asyncio
import logging
import sys
from typing import Optional, Dict, Any
from datetime import datetime

from .config import SystemConfig, load_config
from .workload import WorkloadSubmission
from .power_manager import SolarPowerManager
from .thermal_manager import ThermalManager
from .scheduler import WorkloadScheduler
from .monitor import SystemMonitor


class EdgeComputingNode:
    """
    Complete edge computing node with integrated:
    - Solar power management
    - Thermal management
    - Intelligent workload scheduling
    - System monitoring
    """

    def __init__(self, config: Optional[SystemConfig] = None):
        """
        Initialize edge computing node.

        Args:
            config: System configuration. If None, loads from default location.
        """
        if config is None:
            config = load_config()

        self.config = config
        self.node_id = config.node_id
        self.location = config.location

        # Configure logging
        self._setup_logging()

        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Initializing edge node {self.node_id} at {self.location}")

        # Initialize components
        self.power_manager = SolarPowerManager(config.energy)
        self.thermal_manager = ThermalManager(config.thermal)
        self.scheduler = WorkloadScheduler(
            config.scheduler,
            config.compute,
            self.power_manager
        )
        self.monitor = SystemMonitor(
            config.monitoring,
            self.power_manager,
            self.thermal_manager,
            self.scheduler
        )

        self._is_running = False
        self._shutdown_event = asyncio.Event()

        self.logger.info("Edge node initialized successfully")

    def _setup_logging(self) -> None:
        """Configure logging system."""
        log_level = getattr(logging, self.config.monitoring.log_level.upper(), logging.INFO)

        # Create logs directory if needed
        import os
        log_dir = os.path.dirname(self.config.monitoring.log_file)
        if log_dir:
            os.makedirs(log_dir, exist_ok=True)

        # Configure root logger
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.config.monitoring.log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )

    async def start(self) -> None:
        """
        Start the edge computing node and all its components.
        """
        if self._is_running:
            self.logger.warning("Node already running")
            return

        self.logger.info(f"Starting edge node {self.node_id}")

        try:
            # Start all components
            await self.thermal_manager.start()
            await self.scheduler.start()
            await self.monitor.start()

            self._is_running = True
            self.logger.info(f"Edge node {self.node_id} started successfully")

            # Print startup summary
            self._print_startup_summary()

        except Exception as e:
            self.logger.error(f"Failed to start edge node: {e}")
            await self.stop()
            raise

    async def stop(self) -> None:
        """
        Stop the edge computing node and all its components.
        """
        if not self._is_running:
            return

        self.logger.info(f"Stopping edge node {self.node_id}")

        try:
            # Stop all components
            await self.monitor.stop()
            await self.scheduler.stop()
            await self.thermal_manager.stop()

            self._is_running = False
            self._shutdown_event.set()

            self.logger.info(f"Edge node {self.node_id} stopped successfully")

        except Exception as e:
            self.logger.error(f"Error during shutdown: {e}")

    def _print_startup_summary(self) -> None:
        """Print startup summary to console."""
        print("\n" + "=" * 70)
        print(f"Sustainable Edge Computing Node - {self.node_id}")
        print("=" * 70)
        print(f"Location: {self.location}")
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("\nConfiguration:")
        print(f"  Solar Capacity: {self.config.energy.solar_panel_capacity_watts}W")
        print(f"  Battery Capacity: {self.config.energy.battery_capacity_wh}Wh")
        print(f"  CPU Cores: {self.config.compute.cpu_cores}")
        print(f"  Memory: {self.config.compute.memory_mb}MB")
        print(f"  Max Concurrent Tasks: {self.config.scheduler.max_concurrent_tasks}")
        print("\nStatus:")
        power_status = self.power_manager.update_power_status()
        print(f"  Power Mode: {power_status.power_mode.value}")
        print(f"  Battery: {power_status.battery_charge_percent:.1f}%")
        print(f"  Solar Generation: {power_status.solar_generation_watts:.1f}W")
        thermal_status = self.thermal_manager.get_thermal_status()
        print(f"  Temperature: {thermal_status.current_reading.cpu_temperature:.1f}°C")
        print(f"  Cooling Mode: {thermal_status.cooling_mode.value}")
        print("=" * 70 + "\n")

    def submit_workload(self, workload: WorkloadSubmission) -> bool:
        """
        Submit a workload for execution.

        Args:
            workload: Workload to submit.

        Returns:
            True if submitted successfully, False otherwise.
        """
        if not self._is_running:
            self.logger.error("Cannot submit workload: node not running")
            return False

        return self.scheduler.submit_workload(workload)

    def get_workload_status(self, workload_id: str) -> Optional[WorkloadSubmission]:
        """
        Get status of a workload.

        Args:
            workload_id: ID of the workload.

        Returns:
            WorkloadSubmission if found, None otherwise.
        """
        return self.scheduler.get_workload_status(workload_id)

    def get_node_status(self) -> Dict[str, Any]:
        """
        Get comprehensive node status.

        Returns:
            Dictionary with complete node status.
        """
        return {
            'node_id': self.node_id,
            'location': self.location,
            'is_running': self._is_running,
            'timestamp': datetime.now().isoformat(),
            'power': self.power_manager.get_power_metrics(),
            'thermal': self.thermal_manager.get_thermal_metrics(),
            'scheduler': self.scheduler.get_scheduler_status(),
            'system': self.monitor.get_system_metrics(),
            'sustainability': self.monitor.get_sustainability_metrics(),
            'alerts': self.monitor.get_alerts(),
        }

    def get_monitoring_report(self) -> Dict[str, Any]:
        """
        Get comprehensive monitoring report.

        Returns:
            Detailed monitoring report.
        """
        return self.monitor.get_comprehensive_report()

    async def run_forever(self) -> None:
        """
        Run the node indefinitely until stopped.
        """
        await self.start()

        try:
            # Wait for shutdown signal
            await self._shutdown_event.wait()
        except KeyboardInterrupt:
            self.logger.info("Received keyboard interrupt")
        finally:
            await self.stop()

    async def run_for_duration(self, hours: float) -> None:
        """
        Run the node for a specific duration.

        Args:
            hours: Number of hours to run.
        """
        await self.start()

        try:
            self.logger.info(f"Running for {hours} hours")
            await asyncio.sleep(hours * 3600)
        except KeyboardInterrupt:
            self.logger.info("Received keyboard interrupt")
        finally:
            await self.stop()

    def is_running(self) -> bool:
        """
        Check if node is running.

        Returns:
            True if running, False otherwise.
        """
        return self._is_running

    def __repr__(self) -> str:
        """String representation of the node."""
        return f"EdgeComputingNode(id={self.node_id}, location={self.location}, running={self._is_running})"


async def main():
    """
    Example main function demonstrating node usage.
    """
    # Load configuration
    config = load_config()

    # Create node
    node = EdgeComputingNode(config)

    # Start node
    await node.start()

    # Example: Submit a test workload
    from .workload import (
        WorkloadSubmission,
        WorkloadPriority,
        TaskType,
        ResourceRequirements,
        WorkloadMetadata
    )

    test_workload = WorkloadSubmission(
        name="test_crop_analysis",
        task_type=TaskType.CROP_ANALYSIS,
        priority=WorkloadPriority.HIGH,
        resources=ResourceRequirements(
            cpu_cores=2,
            memory_mb=1024,
            estimated_duration_seconds=300
        ),
        metadata=WorkloadMetadata(
            researcher_name="Test Researcher",
            institution="Test Institution",
            description="Test workload for system validation"
        )
    )

    node.submit_workload(test_workload)

    # Run for a short duration
    await node.run_for_duration(hours=0.1)  # 6 minutes

    # Print final report
    report = node.get_monitoring_report()
    print("\n" + "=" * 70)
    print("Final Monitoring Report")
    print("=" * 70)
    print(f"Node ID: {report.get('node_uptime_hours', 0):.2f} hours")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
