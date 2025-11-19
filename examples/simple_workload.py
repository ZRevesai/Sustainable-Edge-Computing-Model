"""
Simple example demonstrating workload submission to an edge computing node.
"""

import asyncio
import sys
import os

# Add parent directory to path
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
    """Example: Submit and execute a simple workload."""

    print("Sustainable Edge Computing - Simple Workload Example")
    print("=" * 60)

    # Create a simple configuration
    config = SystemConfig()
    config.node_id = "demo-node"
    config.location = "Demo Location"

    # Initialize edge node
    print("\n1. Initializing edge computing node...")
    node = EdgeComputingNode(config)

    # Start the node
    print("2. Starting node...")
    await node.start()

    # Create a workload for crop yield analysis
    print("\n3. Creating crop yield analysis workload...")
    workload = WorkloadSubmission(
        name="maize_yield_analysis",
        task_type=TaskType.CROP_ANALYSIS,
        priority=WorkloadPriority.HIGH,
        resources=ResourceRequirements(
            cpu_cores=2,
            memory_mb=1024,
            storage_mb=500,
            estimated_duration_seconds=60,  # 1 minute for demo
        ),
        metadata=WorkloadMetadata(
            researcher_name="Dr. Jane Researcher",
            institution="Agricultural Research Station",
            project_name="Maize Yield Optimization",
            description="Analyze maize yield data from 2024 growing season",
            tags=["agriculture", "maize", "yield-analysis"]
        )
    )

    # Submit the workload
    print("4. Submitting workload...")
    success = node.submit_workload(workload)

    if success:
        print(f"   ✓ Workload submitted successfully: {workload.workload_id}")
    else:
        print("   ✗ Failed to submit workload")
        await node.stop()
        return

    # Monitor workload status
    print("\n5. Monitoring workload status...")
    for i in range(20):  # Check for 20 iterations
        await asyncio.sleep(5)  # Check every 5 seconds

        status = node.get_workload_status(workload.workload_id)
        if status:
            print(f"   Status: {status.status.value}")

            if status.status.value in ['completed', 'failed', 'cancelled']:
                break

    # Get final status
    final_status = node.get_workload_status(workload.workload_id)
    if final_status:
        print(f"\n6. Final workload status: {final_status.status.value}")
        if final_status.completed_at:
            execution_time = final_status.get_execution_time_seconds()
            print(f"   Execution time: {execution_time:.2f} seconds")

    # Get node status
    print("\n7. Node status:")
    node_status = node.get_node_status()
    print(f"   Power mode: {node_status['power']['power_mode']}")
    print(f"   Battery: {node_status['power']['battery_charge_percent']:.1f}%")
    print(f"   Solar generation: {node_status['power']['solar_generation_watts']:.1f}W")
    print(f"   Temperature: {node_status['thermal']['cpu_temperature']:.1f}°C")
    print(f"   Queued workloads: {node_status['scheduler']['queued_workloads']}")
    print(f"   Running workloads: {node_status['scheduler']['running_workloads']}")
    print(f"   Completed workloads: {node_status['scheduler']['completed_workloads']}")

    # Stop the node
    print("\n8. Stopping node...")
    await node.stop()

    print("\n" + "=" * 60)
    print("Example completed successfully!")


if __name__ == "__main__":
    asyncio.run(main())
