"""
Configuration management for the Sustainable Edge Computing Model.
"""

import yaml
import os
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class EnergyConfig:
    """Configuration for energy management."""
    solar_panel_capacity_watts: float = 1000.0
    battery_capacity_wh: float = 5000.0
    battery_min_charge_percent: float = 20.0
    battery_max_charge_percent: float = 95.0
    energy_buffer_percent: float = 15.0
    solar_efficiency: float = 0.85
    battery_efficiency: float = 0.90


@dataclass
class ComputeConfig:
    """Configuration for compute resources."""
    cpu_cores: int = 8
    memory_mb: int = 16384
    storage_gb: int = 500
    max_cpu_utilization: float = 85.0
    max_memory_utilization: float = 90.0
    min_available_storage_gb: float = 50.0


@dataclass
class SchedulerConfig:
    """Configuration for workload scheduler."""
    scheduling_interval_seconds: int = 30
    max_queue_size: int = 100
    priority_weights: Dict[str, float] = field(default_factory=lambda: {
        'CRITICAL': 1.0,
        'HIGH': 0.7,
        'MEDIUM': 0.4,
        'LOW': 0.2
    })
    enable_energy_aware_scheduling: bool = True
    enable_network_optimization: bool = True
    max_concurrent_tasks: int = 5


@dataclass
class ThermalConfig:
    """Configuration for thermal management."""
    max_temperature_celsius: float = 65.0
    warning_temperature_celsius: float = 55.0
    optimal_temperature_celsius: float = 35.0
    cooling_threshold_celsius: float = 50.0
    thermal_monitoring_interval_seconds: int = 60
    enable_passive_cooling: bool = True
    enable_active_cooling: bool = True


@dataclass
class NetworkConfig:
    """Configuration for network management."""
    max_bandwidth_mbps: float = 10.0
    bandwidth_reservation_percent: float = 10.0
    enable_data_compression: bool = True
    compression_threshold_mb: float = 10.0
    max_upload_size_mb: float = 100.0
    connection_timeout_seconds: int = 30


@dataclass
class MonitoringConfig:
    """Configuration for monitoring and metrics."""
    enable_metrics_collection: bool = True
    metrics_interval_seconds: int = 60
    enable_prometheus_export: bool = True
    prometheus_port: int = 9090
    log_level: str = "INFO"
    log_file: str = "logs/edge_node.log"
    retention_days: int = 30


@dataclass
class SystemConfig:
    """Main system configuration."""
    node_id: str = "edge-node-01"
    location: str = "Unknown"
    timezone: str = "UTC"
    energy: EnergyConfig = field(default_factory=EnergyConfig)
    compute: ComputeConfig = field(default_factory=ComputeConfig)
    scheduler: SchedulerConfig = field(default_factory=SchedulerConfig)
    thermal: ThermalConfig = field(default_factory=ThermalConfig)
    network: NetworkConfig = field(default_factory=NetworkConfig)
    monitoring: MonitoringConfig = field(default_factory=MonitoringConfig)


def load_config(config_path: Optional[str] = None) -> SystemConfig:
    """
    Load configuration from YAML file.

    Args:
        config_path: Path to configuration file. If None, uses default.

    Returns:
        SystemConfig instance with loaded configuration.
    """
    if config_path is None:
        config_path = os.path.join(
            Path(__file__).parent.parent,
            'config',
            'config.yaml'
        )

    if not os.path.exists(config_path):
        print(f"Config file not found at {config_path}, using defaults")
        return SystemConfig()

    with open(config_path, 'r') as f:
        config_data = yaml.safe_load(f)

    return _dict_to_config(config_data)


def _dict_to_config(data: Dict[str, Any]) -> SystemConfig:
    """Convert dictionary to SystemConfig."""
    config = SystemConfig()

    if 'node_id' in data:
        config.node_id = data['node_id']
    if 'location' in data:
        config.location = data['location']
    if 'timezone' in data:
        config.timezone = data['timezone']

    if 'energy' in data:
        config.energy = EnergyConfig(**data['energy'])
    if 'compute' in data:
        config.compute = ComputeConfig(**data['compute'])
    if 'scheduler' in data:
        config.scheduler = SchedulerConfig(**data['scheduler'])
    if 'thermal' in data:
        config.thermal = ThermalConfig(**data['thermal'])
    if 'network' in data:
        config.network = NetworkConfig(**data['network'])
    if 'monitoring' in data:
        config.monitoring = MonitoringConfig(**data['monitoring'])

    return config


def save_config(config: SystemConfig, config_path: str) -> None:
    """
    Save configuration to YAML file.

    Args:
        config: SystemConfig instance to save.
        config_path: Path to save configuration file.
    """
    config_dict = {
        'node_id': config.node_id,
        'location': config.location,
        'timezone': config.timezone,
        'energy': config.energy.__dict__,
        'compute': config.compute.__dict__,
        'scheduler': config.scheduler.__dict__,
        'thermal': config.thermal.__dict__,
        'network': config.network.__dict__,
        'monitoring': config.monitoring.__dict__,
    }

    os.makedirs(os.path.dirname(config_path), exist_ok=True)

    with open(config_path, 'w') as f:
        yaml.dump(config_dict, f, default_flow_style=False, indent=2)
