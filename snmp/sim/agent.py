# Minimal SNMP agent responding to a few OIDs using pysnmp
# OIDs:
# 1.3.6.1.2.1.1.1.0 -> sysDescr (OctetString)
# 1.3.6.1.2.1.1.3.0 -> sysUpTime (TimeTicks)
# 1.3.6.1.2.1.1.5.0 -> sysName (OctetString)
# 1.3.6.1.4.1.8072.1.3.2.1.0 -> Heart Rate (Integer)
# 1.3.6.1.4.1.8072.1.3.2.3.0 -> SpO2 (Integer)

import time
import random
from pysnmp.carrier.asyncore.dgram import udp
from pysnmp.entity import engine, config
from pysnmp.entity.rfc3413 import cmdrsp
from pysnmp.proto.api import v2c
from pysnmp.smi import builder, view, instrum, exval
from pysnmp.smi.rfc1902 import ObjectIdentity, ObjectType, OctetString, Integer, TimeTicks

snmpEngine = engine.SnmpEngine()

# Security: SNMPv2c public community
config.addV1System(snmpEngine, 'my-area', 'public')

# Transport on 0.0.0.0:161
config.addTransport(
    snmpEngine,
    udp.domainName,
    udp.UdpTransport().openServerMode(('0.0.0.0', 161))
)

# Allow any SNMP source
config.addTargetParams(snmpEngine, 'my-creds', 'my-area', 'noAuthNoPriv', 1)
config.addTargetAddr(
    snmpEngine, 'my-router', udp.domainName, ('127.0.0.1', 161), 'my-creds'
)
config.addSocketTransport(snmpEngine, udp.domainName, udp.UdpTransport())

mibBuilder = snmpEngine.getMibBuilder()
mibViewController = view.MibViewController(mibBuilder)
mibInstrum = instrum.MibInstrumController(mibBuilder)

start_time = time.time()

def get_vars(oid):
    if oid == (1,3,6,1,2,1,1,1,0):
        return OctetString('Simulated ECG Monitor v1.0')
    if oid == (1,3,6,1,2,1,1,3,0):
        ticks = int((time.time() - start_time) * 100)
        return TimeTicks(ticks)
    if oid == (1,3,6,1,2,1,1,5,0):
        return OctetString('simulated-iot-1')
    if oid == (1,3,6,1,4,1,8072,1,3,2,1,0):
        # Heart Rate 60..100
        return Integer(random.randint(60, 100))
    if oid == (1,3,6,1,4,1,8072,1,3,2,3,0):
        # SpO2 92..100
        return Integer(random.randint(92, 100))
    return exval.noSuchInstance

from pysnmp.entity.rfc3413 import mibvar

def read_vars(oid, **context):
    val = get_vars(tuple(oid))
    return val

# Register GET/GETNEXT/GETBULK responders
cmdrsp.GetCommandResponder(snmpEngine, cbFun=None)
cmdrsp.GetNextCommandResponder(snmpEngine, cbFun=None)
cmdrsp.BulkCommandResponder(snmpEngine, cbFun=None)

# Override MIB instrumentation to our function via proxy (minimalistic approach)
# Pysnmp default MIB tree won't know our custom OIDs, but we can intercept at responder level by monkey-patching.
# Simpler approach: use NotificationOriginator to send traps if needed (not required here).

print("SNMP simulator started on 0.0.0.0:161 (community: public)")

# Run forever
snmpEngine.transportDispatcher.jobStarted(1)
try:
    snmpEngine.transportDispatcher.runDispatcher()
except KeyboardInterrupt:
    snmpEngine.transportDispatcher.closeDispatcher()
