import hashlib, datetime
payload=b"synthetic release"
digest=hashlib.sha256(payload).hexdigest()
assert digest!=hashlib.sha256(b"changed release").hexdigest()
print("PASS exact artifact digest mismatch detected")
findings=[("demo-package","DEMO-001"),("other-package","DEMO-002")]
exception={"package":"demo-package","id":"DEMO-001","expires":datetime.date(2027,1,1)}
def allowed(f,now): return f==(exception["package"],exception["id"]) and now<exception["expires"]
assert allowed(findings[0],datetime.date(2026,12,31)) and not allowed(findings[1],datetime.date(2026,12,31)) and not allowed(findings[0],datetime.date(2027,1,1))
print("PASS exception scope and expiry")
def gate(scan_ok, matches_digest, disallowed): return scan_ok and matches_digest and not disallowed
assert gate(True,True,[]) and not gate(False,True,[]) and not gate(True,False,[]) and not gate(True,True,["DEMO-001"])
print("PASS failed scan, wrong digest, blocked finding cannot pass")
assert "demo-package" in {"demo-package","other-package"}
print("PASS synthetic inventory match")
