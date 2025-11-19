"""
Solar power and energy management for the edge computing system.
"""

import asyncio
from datetime import datetime, time
from typing import Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum
import math

from .config import EnergyConfig


class PowerMode(Enum):
    """Operating modes based on power availability."""
    FULL_POWER = "full_power"
    OPTIMIZED = "optimized"
    CONSERVE = "conserve"
    MINIMAL = "minimal"
    EMERGENCY = "emergency"


@dataclass
class PowerStatus:
    """Current power system status."""
    timestamp: datetime
    solar_generation_watts: float
    battery_charge_percent: float
    battery_charge_wh: float
    power_consumption_watts: float
    power_mode: PowerMode
    estimated_runtime_hours: float
    is_solar_available: bool
    is_battery_charging: bool


class SolarPowerManager:
    """
    Manages solar power generation, battery storage, and power allocation.
    """

    def __init__(self, config: EnergyConfig):
        """
        Initialize solar power manager.

        Args:
            config: Energy configuration parameters.
        """
        self.config = config
        self.current_battery_wh = config.battery_capacity_wh * 0.7  # Start at 70%
        self.current_solar_watts = 0.0
        self.current_consumption_watts = 100.0  # Base system consumption
        self.power_mode = PowerMode.FULL_POWER
        self._monitoring_task: Optional[asyncio.Task] = None

    def get_solar_generation(self, current_time: Optional[datetime] = None) -> float:
        """
        Calculate current solar power generation based on time of day.

        Uses a sinusoidal model to simulate solar generation patterns.

        Args:
            current_time: Current time (defaults to now).

        Returns:
            Solar power generation in watts.
        """
        if current_time is None:
            current_time = datetime.now()

        hour = current_time.hour + current_time.minute / 60.0

        # Solar generation typically peaks at noon
        # Sunrise ~6am, Sunset ~6pm (simplified model)
        if 6 <= hour <= 18:
            # Sinusoidal generation curve
            normalized_hour = (hour - 6) / 12  # 0 to 1 over daylight
            generation_ratio = math.sin(normalized_hour * math.pi)

            # Apply efficiency and capacity
            max_generation = self.config.solar_panel_capacity_watts * self.config.solar_efficiency

            # Add some variability (weather simulation)
            import random
            weather_factor = random.uniform(0.7, 1.0)

            return max_generation * generation_ratio * weather_factor
        else:
            return 0.0  # No solar at night

    def update_power_status(self, current_time: Optional[datetime] = None) -> PowerStatus:
        """
        Update and return current power status.

        Args:
            current_time: Current time (defaults to now).

        Returns:
            PowerStatus with current system state.
        """
        if current_time is None:
            current_time = datetime.now()

        # Get current solar generation
        self.current_solar_watts = self.get_solar_generation(current_time)

        # Calculate net power (generation - consumption)
        net_power = self.current_solar_watts - self.current_consumption_watts

        # Update battery state
        is_charging = False
        if net_power > 0:
            # Charging battery
            charge_amount_wh = (net_power / 3600) * self.config.battery_efficiency
            self.current_battery_wh = min(
                self.current_battery_wh + charge_amount_wh,
                self.config.battery_capacity_wh * (self.config.battery_max_charge_percent / 100)
            )
            is_charging = True
        else:
            # Discharging battery
            discharge_amount_wh = abs(net_power / 3600) / self.config.battery_efficiency
            self.current_battery_wh = max(
                self.current_battery_wh - discharge_amount_wh,
                0
            )

        # Calculate battery percentage
        battery_percent = (self.current_battery_wh / self.config.battery_capacity_wh) * 100

        # Update power mode based on battery and solar
        self.power_mode = self._determine_power_mode(battery_percent, self.current_solar_watts)

        # Estimate runtime
        if self.current_consumption_watts > 0:
            estimated_runtime = self.current_battery_wh / self.current_consumption_watts
        else:
            estimated_runtime = float('inf')

        return PowerStatus(
            timestamp=current_time,
            solar_generation_watts=self.current_solar_watts,
            battery_charge_percent=battery_percent,
            battery_charge_wh=self.current_battery_wh,
            power_consumption_watts=self.current_consumption_watts,
            power_mode=self.power_mode,
            estimated_runtime_hours=estimated_runtime,
            is_solar_available=self.current_solar_watts > 0,
            is_battery_charging=is_charging
        )

    def _determine_power_mode(self, battery_percent: float, solar_watts: float) -> PowerMode:
        """
        Determine appropriate power mode based on available energy.

        Args:
            battery_percent: Current battery charge percentage.
            solar_watts: Current solar generation in watts.

        Returns:
            Appropriate PowerMode.
        """
        # Emergency mode if battery critically low
        if battery_percent < self.config.battery_min_charge_percent:
            return PowerMode.EMERGENCY

        # Full power if solar is strong and battery is good
        if solar_watts > 500 and battery_percent > 60:
            return PowerMode.FULL_POWER

        # Optimized mode during moderate solar
        if solar_watts > 200 or battery_percent > 50:
            return PowerMode.OPTIMIZED

        # Conserve mode when running on battery
        if battery_percent > 30:
            return PowerMode.CONSERVE

        # Minimal mode when battery is low
        return PowerMode.MINIMAL

    def can_allocate_power(self, required_watts: float) -> bool:
        """
        Check if required power can be allocated.

        Args:
            required_watts: Power requirement in watts.

        Returns:
            True if power can be allocated, False otherwise.
        """
        status = self.update_power_status()

        # Can allocate if:
        # 1. Solar generation covers it, OR
        # 2. Battery has enough charge and we're not in emergency mode
        if self.current_solar_watts >= required_watts:
            return True

        if status.power_mode == PowerMode.EMERGENCY:
            return False

        # Estimate if battery can support this additional load
        total_consumption = self.current_consumption_watts + required_watts
        estimated_runtime_hours = self.current_battery_wh / total_consumption

        # Require at least 2 hours of runtime
        return estimated_runtime_hours >= 2.0

    def allocate_power(self, workload_name: str, watts: float) -> bool:
        """
        Allocate power for a workload.

        Args:
            workload_name: Name of the workload.
            watts: Power requirement in watts.

        Returns:
            True if allocated successfully, False otherwise.
        """
        if self.can_allocate_power(watts):
            self.current_consumption_watts += watts
            return True
        return False

    def release_power(self, workload_name: str, watts: float) -> None:
        """
        Release allocated power after workload completion.

        Args:
            workload_name: Name of the workload.
            watts: Power to release in watts.
        """
        self.current_consumption_watts = max(
            100.0,  # Minimum base consumption
            self.current_consumption_watts - watts
        )

    def get_max_allocatable_power(self) -> float:
        """
        Get maximum power that can be allocated for new workloads.

        Returns:
            Maximum allocatable power in watts.
        """
        status = self.update_power_status()

        if status.power_mode == PowerMode.EMERGENCY:
            return 0.0

        # Maximum based on power mode
        mode_limits = {
            PowerMode.FULL_POWER: 800.0,
            PowerMode.OPTIMIZED: 500.0,
            PowerMode.CONSERVE: 300.0,
            PowerMode.MINIMAL: 150.0,
        }

        max_for_mode = mode_limits.get(status.power_mode, 0.0)

        # Also consider available solar and battery
        available_from_solar = max(0, self.current_solar_watts - self.current_consumption_watts)
        available_from_battery = (self.current_battery_wh * 0.5) / 2  # 50% of battery over 2 hours

        return min(max_for_mode, available_from_solar + available_from_battery)

    def predict_energy_availability(self, hours_ahead: int = 24) -> Dict[int, float]:
        """
        Predict solar energy availability for upcoming hours.

        Args:
            hours_ahead: Number of hours to predict.

        Returns:
            Dictionary mapping hour to predicted available watts.
        """
        current_time = datetime.now()
        predictions = {}

        for hour_offset in range(hours_ahead):
            future_time = datetime(
                current_time.year,
                current_time.month,
                current_time.day,
                (current_time.hour + hour_offset) % 24,
                0
            )
            predicted_solar = self.get_solar_generation(future_time)
            predictions[hour_offset] = predicted_solar

        return predictions

    def is_peak_solar_time(self, current_time: Optional[datetime] = None) -> bool:
        """
        Check if current time is peak solar generation period.

        Args:
            current_time: Time to check (defaults to now).

        Returns:
            True if peak solar time, False otherwise.
        """
        if current_time is None:
            current_time = datetime.now()

        # Peak solar typically 10am - 2pm
        return 10 <= current_time.hour < 14

    def get_power_metrics(self) -> Dict[str, Any]:
        """
        Get comprehensive power metrics for monitoring.

        Returns:
            Dictionary of power metrics.
        """
        status = self.update_power_status()

        return {
            'timestamp': status.timestamp.isoformat(),
            'solar_generation_watts': status.solar_generation_watts,
            'battery_charge_percent': status.battery_charge_percent,
            'battery_charge_wh': status.battery_charge_wh,
            'power_consumption_watts': status.power_consumption_watts,
            'power_mode': status.power_mode.value,
            'estimated_runtime_hours': status.estimated_runtime_hours,
            'is_solar_available': status.is_solar_available,
            'is_battery_charging': status.is_battery_charging,
            'max_allocatable_power_watts': self.get_max_allocatable_power(),
            'is_peak_solar_time': self.is_peak_solar_time(),
        }
