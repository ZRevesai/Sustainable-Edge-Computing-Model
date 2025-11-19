"""
Example demonstrating submission of multiple workloads with different priorities.
"""

import asyncio
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.edge_node import EdgeComputingNode
from src.workload import (
    WorkloadSubmission,
    WorkloadPriority,
    TaskType,
    ResourceRequirements,
    WorkloadMetadata
)
from src.config import SystemConfig


async def main():
    """Example: Submit multiple workloads with different priorities."""

    print("Sustainable Edge Computing - Batch Workload Example")
    print("=" * 60)

    # Initialize node
    config = SystemConfig()
    config.node_id = "batch-demo"
    config.scheduler.max_concurrent_tasks = 3

    node = EdgeComputingNode(config)
    await node.start()

    # Create multiple workloads
    workloads = [
        # Critical: Disease surveillance
        WorkloadSubmission(
            name="disease_outbreak_analysis",
            task_type=TaskType.DISEASE_SURVEILLANCE,
            priority=WorkloadPriority.CRITICAL,
            resources=ResourceRequirements(
                cpu_cores=2,
                memory_mb=2048,
                estimated_duration_seconds=30,
            ),
            metadata=WorkloadMetadata(
                researcher_name="Dr. Health Officer",
                project_name="Disease Surveillance",
                description="Urgent disease outbreak pattern analysis"
            )
        ),

        # High: Climate modeling
        WorkloadSubmission(
            name="drought_prediction",
            task_type=TaskType.CLIMATE_MODELING,
            priority=WorkloadPriority.HIGH,
            resources=ResourceRequirements(
                cpu_cores=4,
                memory_mb=3072,
                estimated_duration_seconds=45,
            ),
            metadata=WorkloadMetadata(
                researcher_name="Dr. Climate Scientist",
                project_name="Drought Prediction",
                description="Regional drought prediction model"
            )
        ),

        # Medium: Soil analysis
        WorkloadSubmission(
            name="soil_quality_assessment",
            task_type=TaskType.SOIL_ANALYSIS,
            priority=WorkloadPriority.MEDIUM,
            resources=ResourceRequirements(
                cpu_cores=2,
                memory_mb=1024,
                estimated_duration_seconds=30,
            ),
            metadata=WorkloadMetadata(
                researcher_name="Dr. Soil Scientist",
                project_name="Soil Health Monitoring",
                description="Quarterly soil quality assessment"
            )
        ),

        # Low: Statistical analysis
        WorkloadSubmission(
            name="historical_data_analysis",
            task_type=TaskType.STATISTICAL_ANALYSIS,
            priority=WorkloadPriority.LOW,
            resources=ResourceRequirements(
                cpu_cores=1,
                memory_mb=512,
                estimated_duration_seconds=40,
            ),
            metadata=WorkloadMetadata(
                researcher_name="Graduate Student",
                project_name="Historical Trends",
                description="Long-term trend analysis"
            )
        ),

        # High: Crop analysis
        WorkloadSubmission(
            name="harvest_optimization",
            task_type=TaskType.CROP_ANALYSIS,
            priority=WorkloadPriority.HIGH,
            resources=ResourceRequirements(
                cpu_cores=3,
                memory_mb=2048,
                estimated_duration_seconds=35,
            ),
            metadata=WorkloadMetadata(
                researcher_name="Dr. Agronomist",
                project_name="Harvest Timing",
                description="Optimal harvest timing calculation"
            )
        ),
    ]

    # Submit all workloads
    print("\nSubmitting workloads...")
    print("-" * 60)
    submitted_ids = []

    for i, workload in enumerate(workloads, 1):
        success = node.submit_workload(workload)
        status_symbol = "✓" if success else "✗"
        print(f"{status_symbol} [{workload.priority.name:8}] {workload.name}")
        if success:
            submitted_ids.append(workload.workload_id)

    print(f"\nSubmitted {len(submitted_ids)} workloads")

    # Monitor execution
    print("\nMonitoring execution...")
    print("-" * 60)

    completed = set()
    while len(completed) < len(submitted_ids):
        await asyncio.sleep(3)

        node_status = node.get_node_status()
        print(f"\r[{datetime.now().strftime('%H:%M:%S')}] "
              f"Queue: {node_status['scheduler']['queued_workloads']} | "
              f"Running: {node_status['scheduler']['running_workloads']} | "
              f"Completed: {node_status['scheduler']['completed_workloads']} | "
              f"Battery: {node_status['power']['battery_charge_percent']:.0f}%",
              end='', flush=True)

        # Check completion
        for wid in submitted_ids:
            if wid not in completed:
                status = node.get_workload_status(wid)
                if status and status.status.value in ['completed', 'failed']:
                    completed.add(wid)

    print("\n\nAll workloads completed!")

    # Print summary
    print("\n" + "=" * 60)
    print("EXECUTION SUMMARY")
    print("=" * 60)

    for wid in submitted_ids:
        status = node.get_workload_status(wid)
        if status:
            exec_time = status.get_execution_time_seconds()
            time_str = f"{exec_time:.1f}s" if exec_time else "N/A"
            print(f"{status.status.value:10} [{status.priority.name:8}] "
                  f"{status.name:30} {time_str}")

    # Final metrics
    print("\n" + "=" * 60)
    print("SUSTAINABILITY METRICS")
    print("=" * 60)
    sustainability = node.get_node_status()['sustainability']
    print(f"Carbon footprint: {sustainability['carbon_footprint_kg']:.3f} kg CO2")
    print(f"Renewable energy ratio: {sustainability['renewable_energy_ratio']:.1%}")
    print(f"Local processing ratio: {sustainability['local_processing_ratio']:.1%}")

    await node.stop()
    print("\nDemo completed!")


if __name__ == "__main__":
    asyncio.run(main())
