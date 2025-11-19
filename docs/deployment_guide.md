# Deployment Guide

## Table of Contents

1. [Pre-Deployment Planning](#pre-deployment-planning)
2. [Hardware Setup](#hardware-setup)
3. [Software Installation](#software-installation)
4. [Configuration](#configuration)
5. [Initial Testing](#initial-testing)
6. [Production Deployment](#production-deployment)
7. [Troubleshooting](#troubleshooting)

---

## Pre-Deployment Planning

### 1.1 Site Assessment

Before deployment, conduct a thorough site assessment:

**Location Requirements:**
- Adequate solar exposure (minimum 5 peak sun hours per day)
- Secure, weatherproof housing location
- Stable network connectivity (even if limited bandwidth)
- Accessible for maintenance
- Protection from extreme weather
- Temperature range: -10°C to 45°C ambient

**Infrastructure Checklist:**
- [ ] Power source verification
- [ ] Network connectivity test
- [ ] Physical security assessment
- [ ] Environmental conditions measured
- [ ] Maintenance access confirmed
- [ ] Local technical support identified

### 1.2 Capacity Planning

Determine your deployment scale based on:

1. **Number of researchers:** How many users will the system support?
2. **Workload types:** What types of computational tasks?
3. **Data volumes:** How much data will be processed locally vs. transmitted?
4. **Energy availability:** What are the solar conditions at your location?
5. **Budget constraints:** What resources are available?

**Recommended Scales:**

| Scale | Researchers | CPU Cores | Memory | Storage | Solar | Battery | Est. Cost |
|-------|------------|-----------|---------|---------|-------|---------|-----------|
| Minimal | 2-5 | 4 | 8GB | 500GB | 500W | 2.5kWh | $5,000 |
| Standard | 5-15 | 8 | 16GB | 1TB | 1kW | 5kWh | $9,000 |
| Large | 15-30 | 16 | 32GB | 2TB | 2kW | 10kWh | $16,000 |
| Regional | 30+ | 32 | 64GB | 4TB | 3kW | 15kWh | $25,000 |

---

## Hardware Setup

### 2.1 Computing Hardware

**Components:**
1. **Server/Workstation**
   - Processor: Multi-core CPU (Intel i5/i7 or AMD Ryzen 5/7)
   - Recommended: Intel NUC or similar small form factor
   - Ensure low power consumption (TDP < 65W)

2. **Memory (RAM)**
   - Minimum: 8GB DDR4
   - Recommended: 16GB or more
   - ECC memory preferred for reliability

3. **Storage**
   - Primary: 256GB SSD (OS and applications)
   - Data: 1TB+ HDD or SSD
   - Consider RAID 1 for redundancy

4. **Network**
   - Gigabit Ethernet adapter
   - Wi-Fi adapter (backup connectivity)
   - Network switch if multiple devices

### 2.2 Solar Power System

**Solar Panels:**
1. Calculate total system power consumption (typically 200-400W under load)
2. Size panels for 3-4x peak consumption to account for:
   - Weather variability
   - Panel efficiency degradation
   - Non-peak hours charging
3. Recommended: 1000W (4x 250W panels) for standard deployment

**Installation:**
- Mount at optimal angle for your latitude
- South-facing in Northern Hemisphere (North-facing in Southern)
- Ensure no shading during peak hours (9am-3pm)
- Secure mounting to withstand wind loads

**Battery System:**
1. **Capacity Calculation:**
   ```
   Required capacity (Wh) = Daily consumption (Wh) × Days of autonomy × Depth of discharge
   Example: 2400Wh × 2 days × 1.2 = 5,760Wh (~5kWh)
   ```

2. **Battery Type:**
   - Lithium Iron Phosphate (LiFePO4) - RECOMMENDED
     - Longer lifespan (5-7 years)
     - Better depth of discharge (80-90%)
     - More stable chemistry
   - Lead-acid (Budget option)
     - Lower cost
     - Shorter lifespan (3-5 years)
     - Limited depth of discharge (50%)

3. **Charge Controller:**
   - MPPT (Maximum Power Point Tracking) type
   - Sized for 125% of solar panel current
   - Temperature compensation features
   - Remote monitoring capability

**Inverter:**
- Pure sine wave (required for computing equipment)
- Capacity: 150% of peak load
- Efficiency >95%

### 2.3 Cooling System

**Passive Cooling:**
- Ventilated enclosure with air gaps
- Heat-dissipating case material
- Thermal mass for temperature regulation

**Active Cooling:**
- Low-power DC fans (5-10W)
- Temperature-controlled activation
- Dust filters (clean monthly)
- Redundant fans for reliability

**Enclosure:**
- IP65-rated (dust-tight, water-resistant)
- Ventilation with dust/insect filters
- Lockable for security
- Adequate space for airflow
- Temperature monitoring sensors

---

## Software Installation

### 3.1 Operating System

**Recommended: Ubuntu Server 22.04 LTS**

1. Download Ubuntu Server:
   ```bash
   wget https://releases.ubuntu.com/22.04/ubuntu-22.04-live-server-amd64.iso
   ```

2. Create bootable USB and install

3. Basic configuration:
   ```bash
   sudo apt update && sudo apt upgrade -y
   sudo apt install -y python3.10 python3-pip git
   ```

### 3.2 System Dependencies

```bash
# Install system packages
sudo apt install -y \
    python3-dev \
    build-essential \
    libssl-dev \
    libffi-dev \
    python3-venv

# Install monitoring tools
sudo apt install -y \
    htop \
    iotop \
    nethogs \
    lm-sensors

# Configure sensors
sudo sensors-detect --auto
```

### 3.3 Sustainable Edge Computing Software

1. **Clone Repository:**
   ```bash
   cd /opt
   sudo git clone https://github.com/your-org/Sustainable-Edge-Computing-Model.git
   cd Sustainable-Edge-Computing-Model
   ```

2. **Create Virtual Environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. **Run Tests:**
   ```bash
   pytest tests/ -v
   ```

---

## Configuration

### 4.1 System Configuration

1. **Copy Example Configuration:**
   ```bash
   cp config/config.example.yaml config/config.yaml
   ```

2. **Edit Configuration:**
   ```bash
   nano config/config.yaml
   ```

3. **Key Configuration Items:**

   ```yaml
   # Customize these values
   node_id: "station-name-node-01"
   location: "Your Research Station, Country"
   timezone: "Your/Timezone"

   energy:
     solar_panel_capacity_watts: 1000.0  # Your actual capacity
     battery_capacity_wh: 5000.0         # Your actual capacity

   compute:
     cpu_cores: 8          # Your actual CPU cores
     memory_mb: 16384      # Your actual RAM
     storage_gb: 500       # Available storage
   ```

### 4.2 Network Configuration

Configure network settings based on your infrastructure:

```yaml
network:
  max_bandwidth_mbps: 10.0  # Your available bandwidth
  enable_data_compression: true
  connection_timeout_seconds: 30
```

### 4.3 Monitoring Configuration

```yaml
monitoring:
  enable_metrics_collection: true
  metrics_interval_seconds: 60
  log_level: "INFO"
  log_file: "logs/edge_node.log"
```

---

## Initial Testing

### 5.1 Hardware Verification

```bash
# Check CPU
lscpu

# Check memory
free -h

# Check disk
df -h

# Check temperatures
sensors

# Check network
ip addr
ping -c 5 8.8.8.8
```

### 5.2 Power System Testing

1. **Test Solar Generation:**
   - Verify panel voltage and current
   - Check MPPT controller readings
   - Monitor battery charging

2. **Test Battery:**
   - Verify capacity and charge level
   - Test discharge under load
   - Verify protection systems

3. **Test System Under Load:**
   ```bash
   # CPU stress test
   stress --cpu 4 --timeout 60s

   # Monitor power consumption
   watch -n 1 sensors
   ```

### 5.3 Software Testing

1. **Run Example Workload:**
   ```bash
   source venv/bin/activate
   python examples/simple_workload.py
   ```

2. **Check Logs:**
   ```bash
   tail -f logs/edge_node.log
   ```

3. **Verify Monitoring:**
   ```bash
   # Run for 5 minutes and check metrics
   python examples/monitoring_test.py
   ```

---

## Production Deployment

### 6.1 Systemd Service Setup

Create a systemd service for automatic startup:

```bash
sudo nano /etc/systemd/system/edge-computing.service
```

```ini
[Unit]
Description=Sustainable Edge Computing Node
After=network.target

[Service]
Type=simple
User=edge-user
WorkingDirectory=/opt/Sustainable-Edge-Computing-Model
Environment="PATH=/opt/Sustainable-Edge-Computing-Model/venv/bin"
ExecStart=/opt/Sustainable-Edge-Computing-Model/venv/bin/python -m src.edge_node
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable edge-computing.service
sudo systemctl start edge-computing.service
sudo systemctl status edge-computing.service
```

### 6.2 Monitoring Setup

1. **Configure Log Rotation:**
   ```bash
   sudo nano /etc/logrotate.d/edge-computing
   ```

   ```
   /opt/Sustainable-Edge-Computing-Model/logs/*.log {
       daily
       rotate 30
       compress
       delaycompress
       missingok
       notifempty
   }
   ```

2. **Setup Alerts:**
   Configure email or SMS alerts for critical events

### 6.3 Backup Configuration

```bash
# Create backup script
sudo nano /usr/local/bin/edge-backup.sh
```

```bash
#!/bin/bash
BACKUP_DIR="/backups/edge-computing"
DATE=$(date +%Y%m%d)

mkdir -p $BACKUP_DIR
tar -czf $BACKUP_DIR/config-$DATE.tar.gz /opt/Sustainable-Edge-Computing-Model/config/
tar -czf $BACKUP_DIR/data-$DATE.tar.gz /opt/Sustainable-Edge-Computing-Model/data/

# Keep last 30 days
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete
```

Add to crontab:
```bash
0 2 * * * /usr/local/bin/edge-backup.sh
```

---

## Troubleshooting

### 7.1 Common Issues

**System Won't Start:**
- Check power supply
- Verify all connections
- Check system logs: `journalctl -u edge-computing.service`

**High Temperature:**
- Check fan operation
- Clean dust filters
- Verify airflow in enclosure
- Check ambient temperature

**Low Solar Generation:**
- Clean solar panels
- Check for shading
- Verify panel connections
- Check MPPT controller

**Network Issues:**
- Verify physical connection
- Check network configuration
- Test connectivity: `ping 8.8.8.8`
- Check firewall settings

### 7.2 Diagnostic Commands

```bash
# Check system status
sudo systemctl status edge-computing.service

# View logs
journalctl -u edge-computing.service -f

# Check resource usage
htop

# Network monitoring
nethogs

# Temperature monitoring
watch -n 1 sensors

# Disk space
df -h

# Check Python environment
source venv/bin/activate
pip list
python -c "import src; print('OK')"
```

### 7.3 Getting Help

- Check documentation: `docs/`
- Review logs: `logs/edge_node.log`
- Run diagnostics: `python examples/diagnostics.py`
- Contact: revesaiz@rcu.ac.zw

---

## Maintenance Schedule

### Daily
- [ ] Check system status
- [ ] Review logs for errors
- [ ] Monitor battery level
- [ ] Check temperature

### Weekly
- [ ] Clean solar panels
- [ ] Inspect hardware
- [ ] Review metrics
- [ ] Check backups

### Monthly
- [ ] Deep system maintenance
- [ ] Update software
- [ ] Test backup restore
- [ ] Generate reports

### Quarterly
- [ ] Comprehensive system audit
- [ ] Review and optimize configuration
- [ ] Stakeholder meeting
- [ ] Update documentation

---

**Document Version:** 1.0
**Last Updated:** 2025
**Maintained by:** revesaiz@rcu.ac.zw
