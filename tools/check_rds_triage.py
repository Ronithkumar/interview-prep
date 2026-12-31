"""RDS reasoning fixtures: local only; no DB or AWS network traffic."""
from datetime import datetime, timezone, timedelta

def deployment_role(kind):
    return {"traditional_multi_az":"standby not readable",
            "multi_az_cluster":"writer plus two readable instances",
            "read_replica":"lag-tolerant reads"}[kind]

def pool_headroom(web_replicas,pool_per_process,workers,pool_per_worker,max_connections,reserve):
    # Simple worst-case budget, not engine resource or proxy capacity model.
    needed=web_replicas*pool_per_process+workers*pool_per_worker
    usable=max_connections-reserve
    return needed,usable,needed<=usable

def error_layer(message):
    # Representative synthetic errors, not universal driver mappings.
    if "certificate verify failed" in message:
        return "TLS"
    if "password authentication failed" in message:
        return "DB authentication"
    if "pool checkout timeout" in message:
        return "pool wait; distinguish new TCP connection"
    if "connection timed out" in message:
        return "transport or path; scope further"
    return "unclassified"

def read_target(needs_freshness,lag_ok):
    return "writer" if needs_freshness or not lag_ok else "eligible reader"

def within_restore_window(t,earliest,latest):
    return earliest<=t<=latest

def commit_decision(status):
    return "verify operation outcome before retry" if status=="ambiguous" else "follow approved idempotent retry policy"

now=datetime(2026,12,31,12,tzinfo=timezone.utc)
start=now-timedelta(days=7);end=now-timedelta(minutes=5)
fixtures=[
("traditional deployment",deployment_role("traditional_multi_az"),"standby not readable"),
("cluster deployment",deployment_role("multi_az_cluster"),"writer plus two readable instances"),
("replica role",deployment_role("read_replica"),"lag-tolerant reads"),
("safe total pool budget",pool_headroom(3,10,2,5,100,20),(40,80,True)),
("unsafe rollout surge",pool_headroom(8,10,2,5,100,20),(90,80,False)),
("pool checkout distinct",error_layer("pool checkout timeout"),"pool wait; distinguish new TCP connection"),
("TCP error distinct",error_layer("connection timed out"),"transport or path; scope further"),
("TLS error distinct",error_layer("certificate verify failed"),"TLS"),
("DB auth error distinct",error_layer("password authentication failed"),"DB authentication"),
("read-after-write",read_target(True,True),"writer"),
("allowed lag read",read_target(False,True),"eligible reader"),
("excessive lag",read_target(False,False),"writer"),
("eligible PITR timestamp",within_restore_window(now-timedelta(hours=1),start,end),True),
("outside retained recovery",within_restore_window(now-timedelta(days=8),start,end),False),
("too recent for known recovery",within_restore_window(now,start,end),False),
("ambiguous commit",commit_decision("ambiguous"),"verify operation outcome before retry"),
]
for n,a,e in fixtures:
    assert a==e,(n,a,e)
    print(f"{n}: {a}")
print(f"{len(fixtures)} offline assertions passed.")
