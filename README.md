# Sustainable Edge Computing Model for Rural Research Institutions

**Author:** Zvinodashe Revesai
**Institution:** Reformed Church University
**Contact:** revesaiz@rcu.ac.zw

## Overview

This project implements an energy-efficient edge computing architecture designed to extend high-performance computational capabilities to rural and underserved research institutions. The system leverages renewable energy sources and intelligent workload scheduling to create distributed computational nodes that reduce bandwidth demands while enhancing local processing capabilities.

## Key Features

### 1. Solar-Powered Microdata Centres
- Modular design using locally available materials
- Advanced thermal management (62% reduction in cooling requirements)
- Minimal specialized expertise required for maintenance

### 2. Intelligent Workload Scheduling
- Dynamic resource allocation based on energy availability
- Research priority-based task scheduling
- Network-aware processing optimization
- Graceful degradation during low energy periods

### 3. Power Management System
- Real-time solar energy monitoring
- Predictive energy availability forecasting
- Adaptive computational resource allocation
- Battery optimization algorithms

### 4. Sustainability Metrics
- 85% reduction in data transmission requirements
- 73% decrease in carbon footprint vs. cloud-centric approaches
- 99.2% system availability in challenging conditions

## Architecture

```
┌─────────────────────────────────────────────────────┐
│           Sustainable Edge Computing Node            │
├─────────────────────────────────────────────────────┤
│                                                      │
│  ┌────────────────┐      ┌──────────────────┐      │
│  │ Solar Power    │─────▶│ Power Management │      │
│  │ System         │      │ Controller       │      │
│  └────────────────┘      └──────────────────┘      │
│                                   │                 │
│                                   ▼                 │
│  ┌────────────────────────────────────────────┐    │
│  │     Intelligent Workload Scheduler         │    │
│  │  - Energy-aware task allocation            │    │
│  │  - Priority-based scheduling                │    │
│  │  - Network optimization                     │    │
│  └────────────────────────────────────────────┘    │
│                       │                             │
│                       ▼                             │
│  ┌────────────────────────────────────────────┐    │
│  │        Compute Resources                   │    │
│  │  - Local data processing                   │    │
│  │  - Agricultural data analysis              │    │
│  │  - Climate modeling                        │    │
│  │  - Disease surveillance                    │    │
│  └────────────────────────────────────────────┘    │
│                                                      │
│  ┌────────────────────────────────────────────┐    │
│  │     Thermal Management System              │    │
│  └────────────────────────────────────────────┘    │
│                                                      │
│  ┌────────────────────────────────────────────┐    │
│  │   Monitoring & Metrics Collection          │    │
│  └────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────┘
```

## Installation

### Prerequisites
- Python 3.9 or higher
- pip package manager
- (Optional) Virtual environment

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd Sustainable-Edge-Computing-Model
```

2. Create and activate virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Linux/Mac
# or
venv\Scripts\activate  # On Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure the system:
```bash
cp config/config.example.yaml config/config.yaml
# Edit config.yaml with your settings
```

## Quick Start

### Running a Single Edge Node

```python
from src.edge_node import EdgeComputingNode
from src.config import load_config

# Load configuration
config = load_config('config/config.yaml')

# Initialize edge node
node = EdgeComputingNode(config)

# Start the node
node.start()
```

### Submitting a Workload

```python
from src.workload import WorkloadSubmission, WorkloadPriority

# Create a workload
workload = WorkloadSubmission(
    name="crop_yield_analysis",
    task_type="data_processing",
    priority=WorkloadPriority.HIGH,
    estimated_duration=3600,  # seconds
    required_memory=2048,  # MB
    required_cpu_cores=2,
    data_size=500  # MB
)

# Submit to scheduler
node.submit_workload(workload)
```

## Configuration

The system uses YAML configuration files. Key configuration sections:

- **energy**: Solar panel capacity, battery specifications
- **compute**: CPU cores, memory, storage
- **scheduler**: Scheduling policies, priorities
- **thermal**: Temperature thresholds, cooling policies
- **network**: Bandwidth limits, data transfer policies

See `config/config.example.yaml` for detailed configuration options.

## Components

### Core Modules

- **`src/edge_node.py`**: Main edge computing node implementation
- **`src/scheduler.py`**: Intelligent workload scheduler
- **`src/power_manager.py`**: Solar power and energy management
- **`src/thermal_manager.py`**: Thermal monitoring and cooling control
- **`src/workload.py`**: Workload definitions and management
- **`src/monitor.py`**: System monitoring and metrics collection

### Utilities

- **`src/utils/metrics.py`**: Sustainability metrics calculation
- **`src/utils/energy_predictor.py`**: Solar energy forecasting
- **`src/utils/network_optimizer.py`**: Network usage optimization

### Governance & Cost Models

- **`governance/framework.md`**: Governance structure documentation
- **`governance/cost_model.py`**: Cost analysis and ROI calculations
- **`governance/deployment_guide.md`**: Deployment best practices

## Research Impact

### Performance Metrics (Field Testing Results)

- **85%** reduction in data transmission requirements
- **73%** decrease in carbon footprint
- **99.2%** system availability
- **317%** increase in data processing capabilities
- **74%** reduction in analysis time for complex models

### Deployment Locations

Field tested at three remote agricultural research stations:
- Zimbabwe
- Malawi
- Zambia

## Use Cases

1. **Agricultural Research**
   - Crop yield data analysis
   - Precision agriculture modeling
   - Soil quality assessment

2. **Climate Science**
   - Local weather pattern analysis
   - Climate change impact studies
   - Environmental monitoring

3. **Public Health**
   - Disease surveillance
   - Epidemiological modeling
   - Health data analysis

## Testing

Run the test suite:

```bash
# All tests
pytest

# With coverage
pytest --cov=src tests/

# Specific test file
pytest tests/test_scheduler.py
```

## Documentation

Comprehensive documentation is available in the `docs/` directory:

- [Architecture Overview](docs/architecture.md)
- [Deployment Guide](docs/deployment.md)
- [API Reference](docs/api_reference.md)
- [Sustainability Metrics](docs/sustainability_metrics.md)

## Contributing

We welcome contributions from the community! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

This project is open-source and available under the MIT License. See [LICENSE](LICENSE) for details.

## Citation

If you use this work in your research, please cite:

```bibtex
@article{revesai2025sustainable,
  title={Sustainable Edge Computing Model for Rural Research Institutions},
  author={Revesai, Zvinodashe},
  journal={Research and Education Networks Conference},
  year={2025},
  institution={Reformed Church University}
}
```

## Support

For questions, issues, or support:
- Email: revesaiz@rcu.ac.zw
- GitHub Issues: [Create an issue](../../issues)

## Acknowledgments

This research was conducted at Reformed Church University and field-tested in collaboration with agricultural research stations across sub-Saharan Africa.

---

**Democratizing access to advanced computational capabilities while prioritizing sustainability.**
