# Real-Time Healthcare IoT Network Monitoring (Zabbix + SNMP + Grafana)

This project spins up a complete monitoring stack using Docker:
- **Zabbix Server** (PostgreSQL backend) + **Zabbix Web (NGINX + PHP-FPM)**
- **Grafana**
- **SNMP Simulator** (snmpsim) as a fake IoT medical device
- Optional **Telegraf** for agent-based metrics on the host

It provisions:
- One fake SNMP device (`simulated-iot-1`) exposed on UDP/161
- One Zabbix host linked with templates and SNMP interface
- A Grafana dashboard wired to Zabbix datasource

> Target OS: Any with Docker & Docker Compose (Linux/macOS/WSL).

## Quick Start

1. **Prereqs**  
   - Install Docker Engine and Docker Compose v2+
   - Ensure ports are free: `80`, `3000`, `10051`, `161/udp`

2. **Start the stack**
   ```bash
   docker compose up -d
   ```

3. **Wait ~2 minutes**, then access:
   - Zabbix Web: http://localhost (user: `Admin`, pass: `zabbix`)
   - Grafana: http://localhost:3000 (user: `admin`, pass: `admin` then set a new one)

4. **Provision Zabbix + Grafana automatically**
   ```bash
   ./provision.sh
   ```

5. **View live data**
   - In Zabbix, go to **Monitoring → Hosts → simulated-iot-1**
   - In Grafana, open the **Healthcare IoT – Overview** dashboard

## What’s inside

```
.
├─ docker-compose.yml
├─ provision.sh
├─ grafana/
│  ├─ datasource.json
│  └─ dashboard.json
├─ snmp/
│  ├─ devices/
│  │  └─ simulated-iot-1.snmprec
│  └─ snmpsim.conf
├─ zabbix/
│  ├─ template_iot_basic.xml
│  └─ api/
│     └─ zbx_provision.py
└─ README.md
```

## Notes

- **Security**: This is a lab setup. For production, add TLS, non-default passwords, restricted firewall rules, and real devices.
- **Extending**:
  - Add more SNMP `.snmprec` files under `snmp/devices/`
  - Import richer Zabbix templates (e.g., vendor MIBs) and map OIDs
  - Connect Grafana to Prometheus for multi-source dashboards

## Defaults

- Zabbix DB: PostgreSQL
- Zabbix Web: http://localhost
- Grafana: http://localhost:3000
- SNMP Sim device: 127.0.0.1:161 (inside the compose network it's `snmpsim:161`)


## Windows (Docker Desktop) Tips
- Ensure **Docker Desktop** is running (the named pipe error usually means it isn't).
- Use **WSL2 backend** (Settings → General → "Use the WSL 2 based engine").
- If GHCR pulls are blocked, this project now uses a **local SNMP simulator** image. No login needed.

## Local SNMP Simulator
The `snmp-sim` service builds from `snmp/sim/` using `pysnmp`. No external registry required.
