#!/usr/bin/env python3
import requests, json, sys, time

ZBX_URL = "http://localhost/api_jsonrpc.php"
ZBX_USER = "Admin"
ZBX_PASS = "zabbix"

def zbx_call(method, params, auth=None, id=1):
    payload = {"jsonrpc":"2.0","method":method,"params":params,"id":id,"auth":auth}
    r = requests.post(ZBX_URL, json=payload)
    r.raise_for_status()
    data = r.json()
    if "error" in data:
        raise RuntimeError(data["error"])
    return data["result"]

def login():
    return zbx_call("user.login", {"user": ZBX_USER, "password": ZBX_PASS})

def ensure_group(auth, name):
    groups = zbx_call("hostgroup.get", {"filter":{"name":[name]}}, auth)
    if groups:
        return groups[0]["groupid"]
    return zbx_call("hostgroup.create", {"name":name}, auth)["groupids"][0]

def import_template(auth, path):
    with open(path, "r", encoding="utf-8") as f:
        xml = f.read()
    params = {
      "format":"xml",
      "rules": { "templates":{"createMissing":True,"updateExisting":True},
                 "groups":{"createMissing":True,"updateExisting":True},
                 "items":{"createMissing":True,"updateExisting":True},
                 "triggers":{"createMissing":True,"updateExisting":True}},
      "source": xml
    }
    return zbx_call("configuration.import", params, auth)

def ensure_template_id(auth, name):
    res = zbx_call("template.get", {"filter":{"host":[name]}}, auth)
    if res:
        return res[0]["templateid"]
    raise RuntimeError("Template not found after import: " + name)

def ensure_host(auth, host, ip, groupid, templateid):
    hosts = zbx_call("host.get", {"filter":{"host":[host]}}, auth)
    if hosts:
        return hosts[0]["hostid"]
    params = {
      "host": host,
      "interfaces": [{
        "type": 2, # SNMP
        "main": 1,
        "useip": 1,
        "ip": ip,
        "dns": "",
        "port": "161",
        "details": {
            "version": 2,
            "bulk": 1,
            "community": "public"
        }
      }],
      "groups": [{"groupid": groupid}],
      "templates": [{"templateid": templateid}]
    }
    return zbx_call("host.create", params, auth)["hostids"][0]

def main():
    print("[*] Logging into Zabbix...")
    auth = login()
    print("[+] Auth OK")
    print("[*] Importing template...")
    import_template(auth, "/work/zabbix/template_iot_basic.xml")
    tplid = ensure_template_id(auth, "Template Healthcare IoT Basic")
    print("[+] Template ready:", tplid)
    grp = ensure_group(auth, "Healthcare IoT")
    print("[+] Group ready:", grp)
    print("[*] Creating host...")
    hostid = ensure_host(auth, "simulated-iot-1", "snmpsim", grp, tplid)
    print("[+] Host ready:", hostid)
    print("[*] Done. You should start seeing data within ~1 minute.")

if __name__ == "__main__":
    main()
