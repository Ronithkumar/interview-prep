"""Synthetic delivery metrics exercise: no network, real service or private data."""
from statistics import median

# A five-day fictional observation window. Categories may overlap.
INTERVENTIONS={4:30,10:60,19:90}
REWORK={5,7,11,12,20}
EVENTS=[
    {"id":item, "lead_mins":10*item,
     "requires_immediate_intervention":item in INTERVENTIONS,
     "failed_recovery_mins":INTERVENTIONS.get(item),
     "unplanned_incident_rework":item in REWORK}
    for item in range(1,21)
]

def ratio(part,total):
    return 100*part/total if total else None

def metrics(events,days):
    assert days>0
    n=len(events)
    failures=[r for r in events if r["requires_immediate_intervention"]]
    recoveries=[r["failed_recovery_mins"] for r in failures
                if r["failed_recovery_mins"] is not None]
    rework=sum(r["unplanned_incident_rework"] for r in events)
    return {
        "deployment_count":n,
        "deployments_per_day":n/days,
        "median_change_lead_minutes":median(r["lead_mins"] for r in events) if n else None,
        "change_fail_percent":ratio(len(failures),n),
        "deployment_rework_percent":ratio(rework,n),
        "median_failed_deployment_recovery_minutes":median(recoveries) if recoveries else None,
    }

expected={"deployment_count":20,"deployments_per_day":4.0,
          "median_change_lead_minutes":105.0,"change_fail_percent":15.0,
          "deployment_rework_percent":25.0,
          "median_failed_deployment_recovery_minutes":60}
sample=metrics(EVENTS,5)
assert sample==expected
# Zero-eligible deployment rates are undefined, not observed zero failures.
empty=metrics([],5)
assert empty["change_fail_percent"] is None and empty["deployment_rework_percent"] is None
assert empty["median_failed_deployment_recovery_minutes"] is None
# An unrelated provider outage is an operational event, not a deployment record.
# This fixture intentionally excludes it from the delivery-metrics sample.

# Value-stream timing exercise: 20 min review work, 240 min review queue,
# 10 min build, 60 min test, 360 min approval queue, 15 min deploy/verify.
active=[20,10,60,15]
waiting=[240,360]
assert sum(active)==105
assert sum(waiting)==600
assert sum(active)+sum(waiting)==705
assert max(waiting)==360
print("Synthetic fixture; denominators and units are explicit.")
for name,value in sample.items():
    print(f"{name}: {value}")
print(f"Value stream: active={sum(active)} min, waiting={sum(waiting)} min, elapsed={sum(active)+sum(waiting)} min")
print("Delivery metrics and value-stream assertions passed.")
