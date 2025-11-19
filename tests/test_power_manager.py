"""
Tests for solar power management system.
"""

import pytest
from datetime import datetime, time

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.power_manager import SolarPowerManager, PowerMode
from src.config import EnergyConfig


class TestSolarPowerManager:
    """Test suite for SolarPowerManager."""

    def test_initialization(self):
        """Test power manager initialization."""
        config = EnergyConfig()
        manager = SolarPowerManager(config)

        assert manager.config == config
        assert manager.current_battery_wh > 0
        assert manager.power_mode == PowerMode.FULL_POWER

    def test_solar_generation_daytime(self):
        """Test solar generation during daytime."""
        config = EnergyConfig(solar_panel_capacity_watts=1000.0)
        manager = SolarPowerManager(config)

        # Test at noon (peak time)
        noon = datetime.now().replace(hour=12, minute=0)
        generation = manager.get_solar_generation(noon)

        assert generation > 0
        assert generation <= config.solar_panel_capacity_watts

    def test_solar_generation_nighttime(self):
        """Test solar generation at night."""
        config = EnergyConfig()
        manager = SolarPowerManager(config)

        # Test at midnight
        midnight = datetime.now().replace(hour=0, minute=0)
        generation = manager.get_solar_generation(midnight)

        assert generation == 0.0

    def test_power_allocation(self):
        """Test power allocation for workloads."""
        config = EnergyConfig()
        manager = SolarPowerManager(config)

        # Should be able to allocate reasonable power
        assert manager.can_allocate_power(200.0) == True

        # Allocate power
        success = manager.allocate_power("test_workload", 200.0)
        assert success == True

        # Release power
        manager.release_power("test_workload", 200.0)
        assert manager.current_consumption_watts >= 100.0

    def test_power_mode_determination(self):
        """Test power mode based on conditions."""
        config = EnergyConfig()
        manager = SolarPowerManager(config)

        # Low battery should trigger emergency mode
        mode = manager._determine_power_mode(battery_percent=10.0, solar_watts=0.0)
        assert mode == PowerMode.EMERGENCY

        # Good battery and high solar should be full power
        mode = manager._determine_power_mode(battery_percent=80.0, solar_watts=600.0)
        assert mode == PowerMode.FULL_POWER

    def test_peak_solar_time(self):
        """Test peak solar time detection."""
        config = EnergyConfig()
        manager = SolarPowerManager(config)

        # 11am should be peak time
        peak_time = datetime.now().replace(hour=11, minute=0)
        assert manager.is_peak_solar_time(peak_time) == True

        # 8am should not be peak time
        non_peak_time = datetime.now().replace(hour=8, minute=0)
        assert manager.is_peak_solar_time(non_peak_time) == False

    def test_energy_prediction(self):
        """Test energy availability prediction."""
        config = EnergyConfig()
        manager = SolarPowerManager(config)

        predictions = manager.predict_energy_availability(hours_ahead=24)

        assert len(predictions) == 24
        # Check that some hours have generation and others don't
        assert any(p > 0 for p in predictions.values())
        assert any(p == 0 for p in predictions.values())

    def test_power_metrics(self):
        """Test power metrics collection."""
        config = EnergyConfig()
        manager = SolarPowerManager(config)

        metrics = manager.get_power_metrics()

        assert 'solar_generation_watts' in metrics
        assert 'battery_charge_percent' in metrics
        assert 'power_mode' in metrics
        assert 'is_solar_available' in metrics


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
