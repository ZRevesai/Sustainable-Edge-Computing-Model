"""
Thermal management system for edge computing nodes.
"""

import asyncio
from typing import Optional, Dict, Any, List
from datetime import datetime
from dataclasses import dataclass
from enum import Enum
import logging

from .config import ThermalConfig


class CoolingMode(Enum):
    """Cooling system modes."""
    OFF = "off"
    PASSIVE = "passive"
    ACTIVE_LOW = "active_low"
    ACTIVE_MEDIUM = "active_medium"
    ACTIVE_HIGH = "active_high"
    EMERGENCY = "emergency"


@dataclass
class ThermalReading:
    """Temperature reading from sensors."""
    timestamp: datetime
    cpu_temperature: float
    ambient_temperature: float
    case_temperature: float


@dataclass
class ThermalStatus:
    """Current thermal system status."""
    timestamp: datetime
    current_reading: ThermalReading
    cooling_mode: CoolingMode
    is_throttling: bool
    thermal_alert: bool
    recommended_cpu_limit: float  # Percentage


class ThermalManager:
    """
    Manages thermal conditions and cooling systems.

    Features:
    - Passive cooling (natural ventilation)
    - Active cooling (fans)
    - Temperature-based CPU throttling
    - Thermal alerts
    """

    def __init__(self, config: ThermalConfig):
        """
        Initialize thermal manager.

        Args:
            config: Thermal configuration.
        """
        self.config = config
        self.cooling_mode = CoolingMode.PASSIVE
        self.current_reading: Optional[ThermalReading] = None
        self.temperature_history: List[ThermalReading] = []
        self.is_throttling = False

        self._monitoring_task: Optional[asyncio.Task] = None
        self._is_running = False

        self.logger = logging.getLogger(__name__)

    async def start(self) -> None:
        """Start thermal monitoring."""
        if self._is_running:
            return

        self._is_running = True
        self._monitoring_task = asyncio.create_task(self._monitoring_loop())
        self.logger.info("Thermal manager started")

    async def stop(self) -> None:
        """Stop thermal monitoring."""
        if not self._is_running:
            return

        self._is_running = False
        if self._monitoring_task:
            self._monitoring_task.cancel()
            try:
                await self._monitoring_task
            except asyncio.CancelledError:
                pass

        self.logger.info("Thermal manager stopped")

    async def _monitoring_loop(self) -> None:
        """Main monitoring loop."""
        while self._is_running:
            try:
                await self._check_temperatures()
                await asyncio.sleep(self.config.thermal_monitoring_interval_seconds)
            except Exception as e:
                self.logger.error(f"Error in thermal monitoring: {e}")
                await asyncio.sleep(5)

    async def _check_temperatures(self) -> None:
        """Check temperatures and adjust cooling."""
        # Get temperature readings
        reading = self._get_temperature_reading()
        self.current_reading = reading

        # Store in history (keep last 100 readings)
        self.temperature_history.append(reading)
        if len(self.temperature_history) > 100:
            self.temperature_history.pop(0)

        # Determine required cooling mode
        required_mode = self._determine_cooling_mode(reading)

        if required_mode != self.cooling_mode:
            await self._set_cooling_mode(required_mode)

        # Check if throttling is needed
        if reading.cpu_temperature > self.config.warning_temperature_celsius:
            if not self.is_throttling:
                self.is_throttling = True
                self.logger.warning(
                    f"Temperature high ({reading.cpu_temperature}°C), enabling throttling"
                )
        else:
            if self.is_throttling:
                self.is_throttling = False
                self.logger.info("Temperature normalized, disabling throttling")

        # Thermal alert for critical temperatures
        if reading.cpu_temperature > self.config.max_temperature_celsius:
            self.logger.critical(
                f"CRITICAL: Temperature {reading.cpu_temperature}°C exceeds maximum!"
            )

    def _get_temperature_reading(self) -> ThermalReading:
        """
        Get current temperature readings from sensors.

        In production, this would interface with actual hardware sensors.
        For now, we simulate readings.

        Returns:
            ThermalReading with current temperatures.
        """
        import random

        # Simulate temperature readings
        # Base temperatures depend on cooling mode
        base_temps = {
            CoolingMode.OFF: 55.0,
            CoolingMode.PASSIVE: 45.0,
            CoolingMode.ACTIVE_LOW: 40.0,
            CoolingMode.ACTIVE_MEDIUM: 35.0,
            CoolingMode.ACTIVE_HIGH: 30.0,
            CoolingMode.EMERGENCY: 25.0,
        }

        base_cpu = base_temps.get(self.cooling_mode, 45.0)

        # Add some random variation
        cpu_temp = base_cpu + random.uniform(-3, 3)
        ambient_temp = 25.0 + random.uniform(-2, 2)
        case_temp = cpu_temp - random.uniform(5, 10)

        return ThermalReading(
            timestamp=datetime.now(),
            cpu_temperature=cpu_temp,
            ambient_temperature=ambient_temp,
            case_temperature=case_temp
        )

    def _determine_cooling_mode(self, reading: ThermalReading) -> CoolingMode:
        """
        Determine required cooling mode based on temperature.

        Args:
            reading: Current temperature reading.

        Returns:
            Required CoolingMode.
        """
        cpu_temp = reading.cpu_temperature

        # Critical temperature - emergency cooling
        if cpu_temp > self.config.max_temperature_celsius:
            return CoolingMode.EMERGENCY

        # High temperature - active high cooling
        if cpu_temp > self.config.warning_temperature_celsius:
            return CoolingMode.ACTIVE_HIGH

        # Above cooling threshold - graduated active cooling
        if cpu_temp > self.config.cooling_threshold_celsius:
            if cpu_temp > self.config.cooling_threshold_celsius + 5:
                return CoolingMode.ACTIVE_MEDIUM
            else:
                return CoolingMode.ACTIVE_LOW

        # Normal operation - passive cooling
        if cpu_temp > self.config.optimal_temperature_celsius:
            if self.config.enable_passive_cooling:
                return CoolingMode.PASSIVE
            else:
                return CoolingMode.OFF

        # Cool enough - turn off cooling
        return CoolingMode.OFF

    async def _set_cooling_mode(self, mode: CoolingMode) -> None:
        """
        Set cooling system mode.

        Args:
            mode: Cooling mode to set.
        """
        old_mode = self.cooling_mode
        self.cooling_mode = mode

        self.logger.info(f"Cooling mode changed: {old_mode.value} -> {mode.value}")

        # In production, this would control actual cooling hardware
        # For now, we just log the change

        # Simulate power consumption changes
        power_usage = {
            CoolingMode.OFF: 0,
            CoolingMode.PASSIVE: 5,
            CoolingMode.ACTIVE_LOW: 15,
            CoolingMode.ACTIVE_MEDIUM: 30,
            CoolingMode.ACTIVE_HIGH: 50,
            CoolingMode.EMERGENCY: 80,
        }

        self.logger.debug(
            f"Cooling power consumption: {power_usage.get(mode, 0)}W"
        )

    def get_recommended_cpu_limit(self) -> float:
        """
        Get recommended CPU usage limit based on thermal conditions.

        Returns:
            Recommended CPU limit as percentage (0-100).
        """
        if not self.current_reading:
            return 100.0

        cpu_temp = self.current_reading.cpu_temperature

        # No throttling if below warning temperature
        if cpu_temp < self.config.warning_temperature_celsius:
            return 100.0

        # Graduated throttling based on temperature
        if cpu_temp > self.config.max_temperature_celsius:
            # Critical - reduce to 30%
            return 30.0
        elif cpu_temp > self.config.warning_temperature_celsius + 5:
            # Very high - reduce to 50%
            return 50.0
        elif cpu_temp > self.config.warning_temperature_celsius:
            # High - reduce to 70%
            return 70.0

        return 100.0

    def get_thermal_status(self) -> ThermalStatus:
        """
        Get current thermal status.

        Returns:
            ThermalStatus with current state.
        """
        if not self.current_reading:
            self.current_reading = self._get_temperature_reading()

        thermal_alert = (
            self.current_reading.cpu_temperature > self.config.warning_temperature_celsius
        )

        return ThermalStatus(
            timestamp=datetime.now(),
            current_reading=self.current_reading,
            cooling_mode=self.cooling_mode,
            is_throttling=self.is_throttling,
            thermal_alert=thermal_alert,
            recommended_cpu_limit=self.get_recommended_cpu_limit()
        )

    def get_thermal_metrics(self) -> Dict[str, Any]:
        """
        Get thermal metrics for monitoring.

        Returns:
            Dictionary of thermal metrics.
        """
        status = self.get_thermal_status()

        # Calculate average temperature over last hour
        if self.temperature_history:
            recent_temps = [r.cpu_temperature for r in self.temperature_history[-60:]]
            avg_temp = sum(recent_temps) / len(recent_temps)
            max_temp = max(recent_temps)
            min_temp = min(recent_temps)
        else:
            avg_temp = max_temp = min_temp = 0.0

        return {
            'timestamp': status.timestamp.isoformat(),
            'cpu_temperature': status.current_reading.cpu_temperature,
            'ambient_temperature': status.current_reading.ambient_temperature,
            'case_temperature': status.current_reading.case_temperature,
            'cooling_mode': status.cooling_mode.value,
            'is_throttling': status.is_throttling,
            'thermal_alert': status.thermal_alert,
            'recommended_cpu_limit': status.recommended_cpu_limit,
            'avg_temperature_1h': avg_temp,
            'max_temperature_1h': max_temp,
            'min_temperature_1h': min_temp,
        }

    def get_cooling_efficiency(self) -> float:
        """
        Calculate cooling system efficiency.

        Returns:
            Efficiency percentage (0-100).
        """
        if not self.current_reading:
            return 0.0

        temp_diff = self.current_reading.cpu_temperature - self.config.optimal_temperature_celsius
        max_diff = self.config.max_temperature_celsius - self.config.optimal_temperature_celsius

        if temp_diff <= 0:
            return 100.0

        # Efficiency drops as temperature rises above optimal
        efficiency = max(0, 100 - (temp_diff / max_diff * 100))

        return efficiency
