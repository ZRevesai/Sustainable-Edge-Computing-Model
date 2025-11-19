"""
System monitoring and metrics collection for edge computing nodes.
"""

import asyncio
import psutil
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, field
import logging

from .config import MonitoringConfig
from .power_manager import SolarPowerManager
from .thermal_manager import ThermalManager
from .scheduler import WorkloadScheduler


@dataclass
class SystemMetrics:
    """System-wide metrics."""
    timestamp: datetime
    cpu_usage_percent: float
    memory_usage_percent: float
    disk_usage_percent: float
    network_sent_mb: float
    network_received_mb: float
    uptime_hours: float


@dataclass
class SustainabilityMetrics:
    """Sustainability-focused metrics."""
    timestamp: datetime
    carbon_footprint_kg: float
    energy_efficiency_ratio: float  # Useful computation / Energy consumed
    local_processing_ratio: float  # Local vs cloud processing
    renewable_energy_ratio: float  # Solar vs grid/battery
    data_transmission_reduction_percent: float


class SystemMonitor:
    """
    Comprehensive monitoring system for edge computing nodes.

    Collects and aggregates:
    - System resource metrics (CPU, memory, disk, network)
    - Power and energy metrics
    - Thermal metrics
    - Workload metrics
    - Sustainability metrics
    """

    def __init__(
        self,
        config: MonitoringConfig,
        power_manager: Optional[SolarPowerManager] = None,
        thermal_manager: Optional[ThermalManager] = None,
        scheduler: Optional[WorkloadScheduler] = None
    ):
        """
        Initialize system monitor.

        Args:
            config: Monitoring configuration.
            power_manager: Power manager instance (optional).
            thermal_manager: Thermal manager instance (optional).
            scheduler: Workload scheduler instance (optional).
        """
        self.config = config
        self.power_manager = power_manager
        self.thermal_manager = thermal_manager
        self.scheduler = scheduler

        self.start_time = datetime.now()
        self.metrics_history: List[Dict[str, Any]] = []

        # Network counters
        self.initial_net_io = psutil.net_io_counters()
        self.total_data_sent_mb = 0.0
        self.total_data_received_mb = 0.0

        # Sustainability tracking
        self.total_energy_consumed_wh = 0.0
        self.total_solar_energy_wh = 0.0
        self.total_computations = 0
        self.local_data_processed_mb = 0.0
        self.cloud_data_transmitted_mb = 0.0

        self._monitoring_task: Optional[asyncio.Task] = None
        self._is_running = False

        self.logger = logging.getLogger(__name__)

    async def start(self) -> None:
        """Start monitoring."""
        if self._is_running:
            return

        self._is_running = True
        self._monitoring_task = asyncio.create_task(self._monitoring_loop())
        self.logger.info("System monitor started")

    async def stop(self) -> None:
        """Stop monitoring."""
        if not self._is_running:
            return

        self._is_running = False
        if self._monitoring_task:
            self._monitoring_task.cancel()
            try:
                await self._monitoring_task
            except asyncio.CancelledError:
                pass

        self.logger.info("System monitor stopped")

    async def _monitoring_loop(self) -> None:
        """Main monitoring loop."""
        while self._is_running:
            try:
                await self._collect_metrics()
                await asyncio.sleep(self.config.metrics_interval_seconds)
            except Exception as e:
                self.logger.error(f"Error in monitoring loop: {e}")
                await asyncio.sleep(5)

    async def _collect_metrics(self) -> None:
        """Collect all metrics."""
        metrics = {
            'timestamp': datetime.now().isoformat(),
            'system': self.get_system_metrics(),
        }

        if self.power_manager:
            metrics['power'] = self.power_manager.get_power_metrics()

        if self.thermal_manager:
            metrics['thermal'] = self.thermal_manager.get_thermal_metrics()

        if self.scheduler:
            metrics['scheduler'] = self.scheduler.get_scheduler_status()

        metrics['sustainability'] = self.get_sustainability_metrics()

        # Store metrics (keep last 24 hours at current interval)
        max_history = int((24 * 3600) / self.config.metrics_interval_seconds)
        self.metrics_history.append(metrics)
        if len(self.metrics_history) > max_history:
            self.metrics_history.pop(0)

    def get_system_metrics(self) -> Dict[str, Any]:
        """
        Get current system metrics.

        Returns:
            Dictionary of system metrics.
        """
        # CPU usage
        cpu_percent = psutil.cpu_percent(interval=1)

        # Memory usage
        memory = psutil.virtual_memory()
        memory_percent = memory.percent

        # Disk usage
        disk = psutil.disk_usage('/')
        disk_percent = disk.percent

        # Network usage
        net_io = psutil.net_io_counters()
        net_sent_mb = (net_io.bytes_sent - self.initial_net_io.bytes_sent) / (1024 ** 2)
        net_recv_mb = (net_io.bytes_recv - self.initial_net_io.bytes_recv) / (1024 ** 2)

        # Uptime
        uptime_hours = (datetime.now() - self.start_time).total_seconds() / 3600

        return {
            'timestamp': datetime.now().isoformat(),
            'cpu_usage_percent': cpu_percent,
            'memory_usage_percent': memory_percent,
            'memory_available_mb': memory.available / (1024 ** 2),
            'disk_usage_percent': disk_percent,
            'disk_free_gb': disk.free / (1024 ** 3),
            'network_sent_mb': net_sent_mb,
            'network_received_mb': net_recv_mb,
            'uptime_hours': uptime_hours,
        }

    def get_sustainability_metrics(self) -> Dict[str, Any]:
        """
        Calculate sustainability metrics.

        Returns:
            Dictionary of sustainability metrics.
        """
        # Calculate carbon footprint (simplified model)
        # Assume grid electricity: 0.5 kg CO2/kWh
        # Solar electricity: 0.05 kg CO2/kWh (manufacturing/maintenance)
        grid_energy_kwh = max(0, self.total_energy_consumed_wh - self.total_solar_energy_wh) / 1000
        solar_energy_kwh = self.total_solar_energy_wh / 1000

        carbon_footprint = (grid_energy_kwh * 0.5) + (solar_energy_kwh * 0.05)

        # Energy efficiency ratio
        if self.total_energy_consumed_wh > 0:
            efficiency_ratio = self.total_computations / self.total_energy_consumed_wh
        else:
            efficiency_ratio = 0.0

        # Local processing ratio
        total_data = self.local_data_processed_mb + self.cloud_data_transmitted_mb
        if total_data > 0:
            local_ratio = self.local_data_processed_mb / total_data
        else:
            local_ratio = 1.0

        # Renewable energy ratio
        if self.total_energy_consumed_wh > 0:
            renewable_ratio = self.total_solar_energy_wh / self.total_energy_consumed_wh
        else:
            renewable_ratio = 0.0

        # Data transmission reduction (compared to cloud-only baseline)
        baseline_transmission = self.local_data_processed_mb  # Would all be transmitted
        actual_transmission = self.cloud_data_transmitted_mb
        if baseline_transmission > 0:
            reduction_percent = (1 - actual_transmission / baseline_transmission) * 100
        else:
            reduction_percent = 0.0

        return {
            'timestamp': datetime.now().isoformat(),
            'carbon_footprint_kg': carbon_footprint,
            'energy_efficiency_ratio': efficiency_ratio,
            'local_processing_ratio': local_ratio,
            'renewable_energy_ratio': renewable_ratio,
            'data_transmission_reduction_percent': reduction_percent,
            'total_energy_consumed_wh': self.total_energy_consumed_wh,
            'total_solar_energy_wh': self.total_solar_energy_wh,
            'total_computations': self.total_computations,
            'local_data_processed_mb': self.local_data_processed_mb,
            'cloud_data_transmitted_mb': self.cloud_data_transmitted_mb,
        }

    def record_computation(
        self,
        energy_consumed_wh: float,
        solar_energy_wh: float,
        data_processed_mb: float,
        data_transmitted_mb: float = 0.0
    ) -> None:
        """
        Record a computation for sustainability tracking.

        Args:
            energy_consumed_wh: Energy consumed in watt-hours.
            solar_energy_wh: Solar energy used in watt-hours.
            data_processed_mb: Data processed locally in megabytes.
            data_transmitted_mb: Data transmitted to cloud in megabytes.
        """
        self.total_computations += 1
        self.total_energy_consumed_wh += energy_consumed_wh
        self.total_solar_energy_wh += solar_energy_wh
        self.local_data_processed_mb += data_processed_mb
        self.cloud_data_transmitted_mb += data_transmitted_mb

    def get_comprehensive_report(self) -> Dict[str, Any]:
        """
        Generate comprehensive monitoring report.

        Returns:
            Dictionary with all system metrics and statistics.
        """
        report = {
            'generated_at': datetime.now().isoformat(),
            'node_uptime_hours': (datetime.now() - self.start_time).total_seconds() / 3600,
            'current_metrics': {
                'system': self.get_system_metrics(),
            }
        }

        if self.power_manager:
            report['current_metrics']['power'] = self.power_manager.get_power_metrics()

        if self.thermal_manager:
            report['current_metrics']['thermal'] = self.thermal_manager.get_thermal_metrics()

        if self.scheduler:
            report['current_metrics']['scheduler'] = self.scheduler.get_scheduler_status()

        report['current_metrics']['sustainability'] = self.get_sustainability_metrics()

        # Add historical statistics
        if self.metrics_history:
            report['statistics'] = self._calculate_statistics()

        return report

    def _calculate_statistics(self) -> Dict[str, Any]:
        """
        Calculate statistics from historical metrics.

        Returns:
            Dictionary of statistical aggregations.
        """
        if not self.metrics_history:
            return {}

        # Calculate averages over last hour
        one_hour_ago = datetime.now() - timedelta(hours=1)
        recent_metrics = [
            m for m in self.metrics_history
            if datetime.fromisoformat(m['timestamp']) > one_hour_ago
        ]

        if not recent_metrics:
            recent_metrics = [self.metrics_history[-1]]

        # System stats
        avg_cpu = sum(m['system']['cpu_usage_percent'] for m in recent_metrics) / len(recent_metrics)
        avg_memory = sum(m['system']['memory_usage_percent'] for m in recent_metrics) / len(recent_metrics)

        stats = {
            'period_hours': 1,
            'avg_cpu_usage_percent': avg_cpu,
            'avg_memory_usage_percent': avg_memory,
        }

        # Power stats
        if self.power_manager and 'power' in recent_metrics[0]:
            avg_solar = sum(m['power']['solar_generation_watts'] for m in recent_metrics) / len(recent_metrics)
            avg_battery = sum(m['power']['battery_charge_percent'] for m in recent_metrics) / len(recent_metrics)
            stats['avg_solar_generation_watts'] = avg_solar
            stats['avg_battery_charge_percent'] = avg_battery

        # Thermal stats
        if self.thermal_manager and 'thermal' in recent_metrics[0]:
            avg_temp = sum(m['thermal']['cpu_temperature'] for m in recent_metrics) / len(recent_metrics)
            stats['avg_cpu_temperature'] = avg_temp

        # Scheduler stats
        if self.scheduler and 'scheduler' in recent_metrics[0]:
            total_completed = recent_metrics[-1]['scheduler']['completed_workloads']
            total_failed = recent_metrics[-1]['scheduler']['failed_workloads']
            if total_completed + total_failed > 0:
                success_rate = (total_completed / (total_completed + total_failed)) * 100
            else:
                success_rate = 100.0
            stats['workload_success_rate_percent'] = success_rate

        return stats

    def get_alerts(self) -> List[Dict[str, Any]]:
        """
        Get current system alerts.

        Returns:
            List of alert dictionaries.
        """
        alerts = []

        # System alerts
        system_metrics = self.get_system_metrics()
        if system_metrics['cpu_usage_percent'] > 90:
            alerts.append({
                'severity': 'warning',
                'component': 'system',
                'message': f"High CPU usage: {system_metrics['cpu_usage_percent']:.1f}%"
            })

        if system_metrics['memory_usage_percent'] > 90:
            alerts.append({
                'severity': 'warning',
                'component': 'system',
                'message': f"High memory usage: {system_metrics['memory_usage_percent']:.1f}%"
            })

        if system_metrics['disk_usage_percent'] > 90:
            alerts.append({
                'severity': 'critical',
                'component': 'system',
                'message': f"Critical disk usage: {system_metrics['disk_usage_percent']:.1f}%"
            })

        # Power alerts
        if self.power_manager:
            power_metrics = self.power_manager.get_power_metrics()
            if power_metrics['battery_charge_percent'] < 20:
                alerts.append({
                    'severity': 'critical',
                    'component': 'power',
                    'message': f"Low battery: {power_metrics['battery_charge_percent']:.1f}%"
                })

        # Thermal alerts
        if self.thermal_manager:
            thermal_status = self.thermal_manager.get_thermal_status()
            if thermal_status.thermal_alert:
                alerts.append({
                    'severity': 'warning',
                    'component': 'thermal',
                    'message': f"High temperature: {thermal_status.current_reading.cpu_temperature:.1f}°C"
                })

        return alerts
