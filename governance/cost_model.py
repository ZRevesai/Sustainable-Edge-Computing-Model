"""
Cost model and ROI calculator for Sustainable Edge Computing deployment.

This module provides tools to estimate deployment costs, operational expenses,
and return on investment for edge computing nodes.
"""

from dataclasses import dataclass
from typing import Dict, Any, List
from enum import Enum


class DeploymentScale(Enum):
    """Deployment scale options."""
    MINIMAL = "minimal"  # Single small station
    STANDARD = "standard"  # Medium research station
    LARGE = "large"  # Large multi-department station
    REGIONAL = "regional"  # Regional hub


@dataclass
class HardwareCosts:
    """Hardware component costs (USD)."""
    # Computing hardware
    server_unit: float = 1200.0  # Small server/workstation
    storage_per_tb: float = 50.0
    memory_per_gb: float = 5.0
    networking_equipment: float = 300.0

    # Solar power system
    solar_panel_per_watt: float = 1.5
    battery_per_wh: float = 0.30
    charge_controller: float = 200.0
    inverter: float = 300.0
    mounting_hardware: float = 400.0

    # Cooling system
    passive_cooling: float = 200.0
    active_cooling_fans: float = 150.0
    temperature_sensors: float = 50.0

    # Enclosure and physical
    weatherproof_enclosure: float = 500.0
    cabling_and_connectors: float = 200.0
    tools_and_equipment: float = 300.0


@dataclass
class OperationalCosts:
    """Annual operational costs (USD)."""
    # Staffing
    technical_coordinator_annual: float = 12000.0  # Part-time/shared role
    local_technician_annual: float = 6000.0  # Part-time
    training_per_person: float = 500.0

    # Maintenance
    annual_maintenance_percent: float = 5.0  # % of hardware cost
    battery_replacement_years: int = 5
    solar_panel_cleaning_monthly: float = 20.0
    hardware_refresh_years: int = 5

    # Connectivity
    internet_monthly: float = 100.0  # Backup connectivity

    # Consumables
    consumables_annual: float = 300.0  # Cleaning supplies, tools, etc.

    # Insurance and contingency
    insurance_annual_percent: float = 2.0  # % of hardware cost
    contingency_percent: float = 10.0  # % of total operational cost


class CostModel:
    """
    Calculate deployment and operational costs for edge computing nodes.
    """

    def __init__(
        self,
        hardware_costs: HardwareCosts = None,
        operational_costs: OperationalCosts = None
    ):
        """
        Initialize cost model.

        Args:
            hardware_costs: Hardware cost parameters.
            operational_costs: Operational cost parameters.
        """
        self.hardware = hardware_costs or HardwareCosts()
        self.operational = operational_costs or OperationalCosts()

    def calculate_hardware_cost(
        self,
        cpu_cores: int = 8,
        memory_gb: int = 16,
        storage_tb: int = 1,
        solar_capacity_watts: int = 1000,
        battery_capacity_wh: int = 5000
    ) -> Dict[str, float]:
        """
        Calculate total hardware deployment cost.

        Args:
            cpu_cores: Number of CPU cores.
            memory_gb: RAM in gigabytes.
            storage_tb: Storage in terabytes.
            solar_capacity_watts: Solar panel capacity.
            battery_capacity_wh: Battery capacity in watt-hours.

        Returns:
            Dictionary with cost breakdown.
        """
        costs = {
            'server': self.hardware.server_unit,
            'storage': storage_tb * self.hardware.storage_per_tb,
            'memory': memory_gb * self.hardware.memory_per_gb,
            'networking': self.hardware.networking_equipment,
            'solar_panels': solar_capacity_watts * self.hardware.solar_panel_per_watt,
            'battery': battery_capacity_wh * self.hardware.battery_per_wh,
            'charge_controller': self.hardware.charge_controller,
            'inverter': self.hardware.inverter,
            'mounting': self.hardware.mounting_hardware,
            'cooling': self.hardware.passive_cooling + self.hardware.active_cooling_fans,
            'sensors': self.hardware.temperature_sensors,
            'enclosure': self.hardware.weatherproof_enclosure,
            'cabling': self.hardware.cabling_and_connectors,
            'tools': self.hardware.tools_and_equipment,
        }

        costs['subtotal'] = sum(costs.values())
        costs['shipping_and_import'] = costs['subtotal'] * 0.15  # 15% estimate
        costs['installation'] = 1000.0  # Installation labor

        costs['total'] = costs['subtotal'] + costs['shipping_and_import'] + costs['installation']

        return costs

    def calculate_annual_operational_cost(
        self,
        hardware_cost: float,
        num_staff_to_train: int = 3
    ) -> Dict[str, float]:
        """
        Calculate annual operational costs.

        Args:
            hardware_cost: Total hardware investment.
            num_staff_to_train: Number of staff needing training.

        Returns:
            Dictionary with annual cost breakdown.
        """
        costs = {
            'technical_coordinator': self.operational.technical_coordinator_annual,
            'local_technician': self.operational.local_technician_annual,
            'training': num_staff_to_train * self.operational.training_per_person / 3,  # Amortize over 3 years
            'maintenance': hardware_cost * (self.operational.annual_maintenance_percent / 100),
            'solar_cleaning': self.operational.solar_panel_cleaning_monthly * 12,
            'internet': self.operational.internet_monthly * 12,
            'consumables': self.operational.consumables_annual,
            'insurance': hardware_cost * (self.operational.insurance_annual_percent / 100),
        }

        costs['subtotal'] = sum(costs.values())
        costs['contingency'] = costs['subtotal'] * (self.operational.contingency_percent / 100)
        costs['total'] = costs['subtotal'] + costs['contingency']

        return costs

    def calculate_5year_tco(
        self,
        deployment_scale: DeploymentScale = DeploymentScale.STANDARD
    ) -> Dict[str, Any]:
        """
        Calculate 5-year total cost of ownership.

        Args:
            deployment_scale: Scale of deployment.

        Returns:
            Dictionary with 5-year TCO breakdown.
        """
        # Scale parameters based on deployment
        scale_params = {
            DeploymentScale.MINIMAL: {
                'cpu_cores': 4,
                'memory_gb': 8,
                'storage_tb': 0.5,
                'solar_watts': 500,
                'battery_wh': 2500,
                'staff_to_train': 2
            },
            DeploymentScale.STANDARD: {
                'cpu_cores': 8,
                'memory_gb': 16,
                'storage_tb': 1,
                'solar_watts': 1000,
                'battery_wh': 5000,
                'staff_to_train': 3
            },
            DeploymentScale.LARGE: {
                'cpu_cores': 16,
                'memory_gb': 32,
                'storage_tb': 2,
                'solar_watts': 2000,
                'battery_wh': 10000,
                'staff_to_train': 5
            },
            DeploymentScale.REGIONAL: {
                'cpu_cores': 32,
                'memory_gb': 64,
                'storage_tb': 4,
                'solar_watts': 3000,
                'battery_wh': 15000,
                'staff_to_train': 7
            }
        }

        params = scale_params[deployment_scale]

        # Initial hardware cost
        hardware_costs = self.calculate_hardware_cost(
            params['cpu_cores'],
            params['memory_gb'],
            params['storage_tb'],
            params['solar_watts'],
            params['battery_wh']
        )

        # Annual operational costs
        annual_ops = self.calculate_annual_operational_cost(
            hardware_costs['total'],
            params['staff_to_train']
        )

        # Calculate 5-year costs
        year_costs = []
        for year in range(1, 6):
            year_cost = {
                'year': year,
                'operational': annual_ops['total']
            }

            # Battery replacement in year 5
            if year == 5:
                battery_replacement = params['battery_wh'] * self.hardware.battery_per_wh
                year_cost['battery_replacement'] = battery_replacement
            else:
                year_cost['battery_replacement'] = 0

            year_cost['total'] = year_cost['operational'] + year_cost['battery_replacement']
            year_costs.append(year_cost)

        total_5year = hardware_costs['total'] + sum(y['total'] for y in year_costs)

        return {
            'deployment_scale': deployment_scale.value,
            'initial_hardware_cost': hardware_costs['total'],
            'hardware_breakdown': hardware_costs,
            'annual_operational_cost': annual_ops['total'],
            'operational_breakdown': annual_ops,
            'yearly_costs': year_costs,
            'total_5year_tco': total_5year,
            'average_annual_cost': total_5year / 5,
            'average_monthly_cost': total_5year / 60,
        }

    def calculate_roi(
        self,
        deployment_scale: DeploymentScale = DeploymentScale.STANDARD,
        researchers_supported: int = 10,
        time_savings_hours_per_researcher_per_month: float = 20,
        researcher_hourly_value: float = 25.0,
        publications_enabled_per_year: int = 3,
        value_per_publication: float = 5000.0
    ) -> Dict[str, Any]:
        """
        Calculate return on investment.

        Args:
            deployment_scale: Scale of deployment.
            researchers_supported: Number of researchers using the system.
            time_savings_hours_per_researcher_per_month: Time saved per researcher monthly.
            researcher_hourly_value: Value of researcher time per hour.
            publications_enabled_per_year: Additional publications enabled.
            value_per_publication: Value attributed to each publication.

        Returns:
            Dictionary with ROI analysis.
        """
        # Get costs
        tco = self.calculate_5year_tco(deployment_scale)

        # Calculate annual benefits
        time_savings_benefit = (
            researchers_supported *
            time_savings_hours_per_researcher_per_month *
            12 *
            researcher_hourly_value
        )

        publication_benefit = publications_enabled_per_year * value_per_publication

        # Additional benefits (harder to quantify)
        capacity_building_benefit = 2000.0  # Training and skills
        community_impact_benefit = 3000.0  # Broader impacts

        annual_benefit = (
            time_savings_benefit +
            publication_benefit +
            capacity_building_benefit +
            community_impact_benefit
        )

        five_year_benefit = annual_benefit * 5

        # Calculate ROI
        net_benefit = five_year_benefit - tco['total_5year_tco']
        roi_percent = (net_benefit / tco['total_5year_tco']) * 100

        # Payback period
        cumulative_benefit = 0
        cumulative_cost = tco['initial_hardware_cost']
        payback_months = None

        for month in range(1, 61):  # 5 years
            cumulative_benefit += annual_benefit / 12
            if month > 12:
                cumulative_cost += tco['average_monthly_cost']

            if cumulative_benefit >= cumulative_cost and payback_months is None:
                payback_months = month

        return {
            'deployment_scale': deployment_scale.value,
            'investment': tco['total_5year_tco'],
            'benefits': {
                'time_savings_annual': time_savings_benefit,
                'publication_value_annual': publication_benefit,
                'capacity_building_annual': capacity_building_benefit,
                'community_impact_annual': community_impact_benefit,
                'total_annual': annual_benefit,
                'total_5year': five_year_benefit,
            },
            'net_benefit_5year': net_benefit,
            'roi_percent': roi_percent,
            'payback_months': payback_months,
            'benefit_cost_ratio': five_year_benefit / tco['total_5year_tco'],
        }

    def compare_cloud_vs_edge(
        self,
        monthly_data_processing_gb: float = 500,
        cloud_compute_cost_per_hour: float = 0.50,
        cloud_storage_cost_per_gb_per_month: float = 0.023,
        data_transfer_cost_per_gb: float = 0.09,
        avg_compute_hours_per_month: float = 100
    ) -> Dict[str, Any]:
        """
        Compare edge computing costs vs cloud-only approach.

        Args:
            monthly_data_processing_gb: Data processed monthly (GB).
            cloud_compute_cost_per_hour: Cloud compute hourly cost.
            cloud_storage_cost_per_gb_per_month: Cloud storage monthly cost per GB.
            data_transfer_cost_per_gb: Data transfer cost per GB.
            avg_compute_hours_per_month: Average compute hours monthly.

        Returns:
            Dictionary with cost comparison.
        """
        # Edge computing costs
        edge_tco = self.calculate_5year_tco(DeploymentScale.STANDARD)
        edge_monthly_cost = edge_tco['average_monthly_cost']

        # Cloud costs (monthly)
        cloud_compute = avg_compute_hours_per_month * cloud_compute_cost_per_hour
        cloud_storage = monthly_data_processing_gb * cloud_storage_cost_per_gb_per_month

        # Assume 85% data reduction with edge (based on research findings)
        data_transmitted_gb = monthly_data_processing_gb * 0.15
        cloud_transfer = data_transmitted_gb * data_transfer_cost_per_gb

        cloud_monthly_cost = cloud_compute + cloud_storage + cloud_transfer

        # 5-year comparison
        edge_5year = edge_tco['total_5year_tco']
        cloud_5year = cloud_monthly_cost * 60

        savings = cloud_5year - edge_5year
        savings_percent = (savings / cloud_5year) * 100

        return {
            'edge_computing': {
                'monthly_cost': edge_monthly_cost,
                'annual_cost': edge_monthly_cost * 12,
                '5year_cost': edge_5year,
            },
            'cloud_computing': {
                'monthly_cost': cloud_monthly_cost,
                'compute_monthly': cloud_compute,
                'storage_monthly': cloud_storage,
                'transfer_monthly': cloud_transfer,
                'annual_cost': cloud_monthly_cost * 12,
                '5year_cost': cloud_5year,
            },
            'comparison': {
                'monthly_savings': cloud_monthly_cost - edge_monthly_cost,
                '5year_savings': savings,
                'savings_percent': savings_percent,
                'data_transmission_reduction_percent': 85.0,
                'carbon_reduction_kg_5year': cloud_5year * 0.5 * 0.73,  # 73% reduction from research
            }
        }


def print_cost_report(scale: DeploymentScale = DeploymentScale.STANDARD):
    """
    Print a comprehensive cost report.

    Args:
        scale: Deployment scale to analyze.
    """
    model = CostModel()

    print("\n" + "=" * 80)
    print(f"SUSTAINABLE EDGE COMPUTING - COST ANALYSIS")
    print(f"Deployment Scale: {scale.value.upper()}")
    print("=" * 80)

    # TCO Analysis
    tco = model.calculate_5year_tco(scale)
    print("\n5-YEAR TOTAL COST OF OWNERSHIP")
    print("-" * 80)
    print(f"Initial Hardware Investment:    ${tco['initial_hardware_cost']:>12,.2f}")
    print(f"Annual Operational Cost:        ${tco['annual_operational_cost']:>12,.2f}")
    print(f"5-Year Total Cost:              ${tco['total_5year_tco']:>12,.2f}")
    print(f"Average Monthly Cost:           ${tco['average_monthly_cost']:>12,.2f}")

    # ROI Analysis
    roi = model.calculate_roi(scale)
    print("\n" + "=" * 80)
    print("RETURN ON INVESTMENT (5-YEAR)")
    print("-" * 80)
    print(f"Total Investment:               ${roi['investment']:>12,.2f}")
    print(f"Total Benefits:                 ${roi['benefits']['total_5year']:>12,.2f}")
    print(f"Net Benefit:                    ${roi['net_benefit_5year']:>12,.2f}")
    print(f"ROI:                            {roi['roi_percent']:>12,.1f}%")
    print(f"Payback Period:                 {roi['payback_months']:>12} months")
    print(f"Benefit-Cost Ratio:             {roi['benefit_cost_ratio']:>12,.2f}:1")

    # Cloud Comparison
    comparison = model.compare_cloud_vs_edge()
    print("\n" + "=" * 80)
    print("EDGE vs CLOUD COMPARISON (5-YEAR)")
    print("-" * 80)
    print(f"Edge Computing Total:           ${comparison['edge_computing']['5year_cost']:>12,.2f}")
    print(f"Cloud Computing Total:          ${comparison['cloud_computing']['5year_cost']:>12,.2f}")
    print(f"Cost Savings:                   ${comparison['comparison']['5year_savings']:>12,.2f}")
    print(f"Savings Percentage:             {comparison['comparison']['savings_percent']:>12,.1f}%")
    print(f"Carbon Reduction:               {comparison['comparison']['carbon_reduction_kg_5year']:>12,.1f} kg CO2")
    print(f"Data Transmission Reduction:    {comparison['comparison']['data_transmission_reduction_percent']:>12,.1f}%")

    print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    # Generate reports for all scales
    for scale in DeploymentScale:
        print_cost_report(scale)
