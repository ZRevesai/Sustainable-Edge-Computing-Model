"""
Example demonstrating cost analysis and ROI calculations.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from governance.cost_model import CostModel, DeploymentScale, print_cost_report


def main():
    """Example: Cost analysis and comparison."""

    print("\n" + "=" * 80)
    print("SUSTAINABLE EDGE COMPUTING - COST ANALYSIS EXAMPLES")
    print("=" * 80)

    model = CostModel()

    # Example 1: Compare different deployment scales
    print("\n\nEXAMPLE 1: Deployment Scale Comparison")
    print("-" * 80)

    scales_to_compare = [
        DeploymentScale.MINIMAL,
        DeploymentScale.STANDARD,
        DeploymentScale.LARGE
    ]

    print(f"\n{'Scale':<15} {'Initial Cost':<15} {'Annual Cost':<15} {'5-Year TCO':<15}")
    print("-" * 60)

    for scale in scales_to_compare:
        tco = model.calculate_5year_tco(scale)
        print(f"{scale.value:<15} "
              f"${tco['initial_hardware_cost']:>12,.0f}  "
              f"${tco['annual_operational_cost']:>12,.0f}  "
              f"${tco['total_5year_tco']:>12,.0f}")

    # Example 2: ROI Analysis for standard deployment
    print("\n\nEXAMPLE 2: Return on Investment Analysis")
    print("-" * 80)
    print("Scenario: Standard deployment supporting 10 researchers")

    roi = model.calculate_roi(
        deployment_scale=DeploymentScale.STANDARD,
        researchers_supported=10,
        time_savings_hours_per_researcher_per_month=20,
        researcher_hourly_value=25.0,
        publications_enabled_per_year=3,
        value_per_publication=5000.0
    )

    print(f"\nInvestment (5-year TCO):        ${roi['investment']:>12,.2f}")
    print(f"Total Benefits (5-year):        ${roi['benefits']['total_5year']:>12,.2f}")
    print(f"Net Benefit:                    ${roi['net_benefit_5year']:>12,.2f}")
    print(f"Return on Investment:           {roi['roi_percent']:>12,.1f}%")
    print(f"Payback Period:                 {roi['payback_months']:>12} months")
    print(f"Benefit-Cost Ratio:             {roi['benefit_cost_ratio']:>12,.2f}:1")

    print("\nBenefit Breakdown (Annual):")
    print(f"  Time Savings:                 ${roi['benefits']['time_savings_annual']:>12,.2f}")
    print(f"  Publication Value:            ${roi['benefits']['publication_value_annual']:>12,.2f}")
    print(f"  Capacity Building:            ${roi['benefits']['capacity_building_annual']:>12,.2f}")
    print(f"  Community Impact:             ${roi['benefits']['community_impact_annual']:>12,.2f}")

    # Example 3: Cloud vs Edge Comparison
    print("\n\nEXAMPLE 3: Cloud vs Edge Cost Comparison")
    print("-" * 80)
    print("Scenario: 500GB monthly data processing")

    comparison = model.compare_cloud_vs_edge(
        monthly_data_processing_gb=500,
        cloud_compute_cost_per_hour=0.50,
        avg_compute_hours_per_month=100
    )

    print(f"\n{'Option':<20} {'Monthly':<15} {'Annual':<15} {'5-Year':<15}")
    print("-" * 65)
    print(f"{'Edge Computing':<20} "
          f"${comparison['edge_computing']['monthly_cost']:>12,.2f}  "
          f"${comparison['edge_computing']['annual_cost']:>12,.2f}  "
          f"${comparison['edge_computing']['5year_cost']:>12,.2f}")
    print(f"{'Cloud Computing':<20} "
          f"${comparison['cloud_computing']['monthly_cost']:>12,.2f}  "
          f"${comparison['cloud_computing']['annual_cost']:>12,.2f}  "
          f"${comparison['cloud_computing']['5year_cost']:>12,.2f}")

    print(f"\nCost Savings:")
    print(f"  Monthly:                      ${comparison['comparison']['monthly_savings']:>12,.2f}")
    print(f"  5-Year:                       ${comparison['comparison']['5year_savings']:>12,.2f}")
    print(f"  Percentage:                   {comparison['comparison']['savings_percent']:>12,.1f}%")

    print(f"\nEnvironmental Impact:")
    print(f"  Data Transmission Reduction:  {comparison['comparison']['data_transmission_reduction_percent']:>12,.1f}%")
    print(f"  Carbon Reduction (5-year):    {comparison['comparison']['carbon_reduction_kg_5year']:>12,.1f} kg CO2")

    # Example 4: Sensitivity Analysis
    print("\n\nEXAMPLE 4: ROI Sensitivity to Researcher Count")
    print("-" * 80)

    print(f"\n{'Researchers':<15} {'Annual Benefit':<20} {'ROI %':<15} {'Payback (months)':<20}")
    print("-" * 70)

    for num_researchers in [5, 10, 15, 20]:
        roi = model.calculate_roi(
            deployment_scale=DeploymentScale.STANDARD,
            researchers_supported=num_researchers
        )
        print(f"{num_researchers:<15} "
              f"${roi['benefits']['total_annual']:>17,.2f}  "
              f"{roi['roi_percent']:>12,.1f}%  "
              f"{roi['payback_months']:>17}")

    # Example 5: Comprehensive reports for all scales
    print("\n\n" + "=" * 80)
    print("COMPREHENSIVE COST REPORTS BY DEPLOYMENT SCALE")
    print("=" * 80)

    for scale in DeploymentScale:
        print_cost_report(scale)

    print("\n" + "=" * 80)
    print("Cost analysis examples completed!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
