#!/usr/bin/env bash
set -euo pipefail

# Wait for Zabbix API
echo "[*] Waiting for Zabbix API to be ready..."
for i in {1..60}; do
  if curl -sSf http://localhost/api_jsonrpc.php >/dev/null 2>&1; then
    break
  fi
  sleep 2
done

echo "[*] Importing Zabbix template and creating host..."
docker exec -i zbx-server mkdir -p /work/zabbix/api || true
docker cp ./zabbix/template_iot_basic.xml zbx-server:/work/zabbix/template_iot_basic.xml
docker cp ./zabbix/api/zbx_provision.py zbx-server:/work/zabbix/api/zbx_provision.py
docker exec -i zbx-server apk add --no-cache py3-requests >/dev/null 2>&1 || true
docker exec -i zbx-server python3 /work/zabbix/api/zbx_provision.py

echo "[*] Installing Zabbix plugin in Grafana..."
docker exec -i grafana grafana-cli plugins install alexanderzobnin-zabbix-app >/dev/null
docker restart grafana

echo "[*] Provisioning Grafana datasource and dashboard..."
# Give Grafana a moment after restart
sleep 10
GRAFANA_URL="http://localhost:3000"
GRAFANA_USER="admin"
GRAFANA_PASS="admin"

# Create API token
TOKEN=$(curl -s -u $GRAFANA_USER:$GRAFANA_PASS -X POST "$GRAFANA_URL/api/auth/keys" -H "Content-Type: application/json" \
  -d '{"name":"setup-token","role":"Admin"}' | jq -r .key)

# Create datasource
curl -s -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -X POST \
  "$GRAFANA_URL/api/datasources" --data-binary @grafana/datasource.json >/dev/null

# Import dashboard
curl -s -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -X POST \
  "$GRAFANA_URL/api/dashboards/db" --data-binary @grafana/dashboard.json >/dev/null

echo "[+] Provisioning complete. Open Grafana at http://localhost:3000"
