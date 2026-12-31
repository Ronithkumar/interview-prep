"""Offline VPC reasoning fixture. No AWS CLI/API calls or external resources."""
from ipaddress import ip_address, ip_network

def selected_route(routes, destination):
    # Longest prefix for unique CIDR candidates only. AWS ties and prefix lists
    # require additional route-priority rules, deliberately not modeled here.
    dest = ip_address(destination)
    matching = [(ip_network(c), target, state) for c,target,state in routes
                if dest.version == ip_network(c).version and dest in ip_network(c)]
    if not matching:
        return None
    length = max(c.prefixlen for c,_,_ in matching)
    best = [r for r in matching if r[0].prefixlen == length]
    if len(best) != 1:
        return "equal-prefix tie: inspect AWS route priorities"
    cidr,target,state = best[0]
    return (str(cidr),target,state)

def acl_decision(rules, address, dest_port):
    # Synthetic TCP-only, single-direction rules. No SG/state inference.
    ip = ip_address(address)
    for number, cidr, lo, hi, action in sorted(rules):
        net = ip_network(cidr)
        if ip.version == net.version and ip in net and lo <= dest_port <= hi:
            return action
    return "deny"

def capacity(cidr):
    return ip_network(cidr).num_addresses - 5

def nonoverlap(a,b):
    return not ip_network(a).overlaps(ip_network(b))

def flow_hint(action,status):
    if status != "OK":
        return "incomplete evidence"
    if action == "REJECT":
        return "compare SG, ACL and connection context"
    return "check runtime outcome; accepted flow is not app success"

routes=[("0.0.0.0/0","nat-a","active"),("10.0.0.0/16","local","active"),("172.20.0.0/16","pcx-b","blackhole"),("::/0","eigw","active")]
acl=[(100,"10.0.1.0/24",443,443,"deny"),(200,"10.0.0.0/16",443,443,"allow"),(300,"10.0.0.0/16",32768,60999,"allow")]
fixtures=[
("default->NAT", selected_route(routes,"203.0.113.10"),("0.0.0.0/0","nat-a","active")),
("local route",selected_route(routes,"10.0.10.8"),("10.0.0.0/16","local","active")),
("specific blackhole",selected_route(routes,"172.20.2.1"),("172.20.0.0/16","pcx-b","blackhole")),
("IPv6 independent",selected_route(routes,"2001:db8::1"),("::/0","eigw","active")),
("ACL ordered deny",acl_decision(acl,"10.0.1.7",443),"deny"),
("ACL permitted 443",acl_decision(acl,"10.0.2.7",443),"allow"),
("ACL return example",acl_decision(acl,"10.0.2.7",40000),"allow"),
("ACL unmatched return",acl_decision(acl,"10.0.2.7",65000),"deny"),
("/24 normal capacity",capacity("10.0.0.0/24"),251),
("/28 normal capacity",capacity("10.0.0.0/28"),11),
("overlap disallowed",nonoverlap("10.0.0.0/16","10.0.1.0/24"),False),
("distinct CIDRs",nonoverlap("10.0.0.0/16","10.1.0.0/16"),True),
("reject evidence",flow_hint("REJECT","OK"),"compare SG, ACL and connection context"),
("accept evidence",flow_hint("ACCEPT","OK"),"check runtime outcome; accepted flow is not app success"),
("skip data evidence",flow_hint("ACCEPT","SKIPDATA"),"incomplete evidence"),
("tie not modeled",selected_route(routes+[("0.0.0.0/0","other","active")],"203.0.113.10"),"equal-prefix tie: inspect AWS route priorities"),
]
for label,actual,expected in fixtures:
    assert actual == expected,(label,actual,expected)
    print(f"{label}: {actual}")
print(f"{len(fixtures)} offline assertions passed.")
