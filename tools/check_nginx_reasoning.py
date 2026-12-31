"""Offline reverse-proxy decision illustrations, not Nginx execution."""
def prefix_uri(path, location, replacement=None):
    assert path.startswith(location)
    if replacement is None:return path
    return replacement+path[len(location):]
assert prefix_uri("/api/users","/api/","/")=="/users"
assert prefix_uri("/api/users","/api/")=="/api/users"
assert prefix_uri("/api/","/api/","/")=="/"
def phase(connected, header_received, timeout):
    if not connected and timeout:return "connection establishment"
    if connected and not header_received and timeout:return "upstream response"
    if connected and header_received:return "inspect progress and delivery"
    return "inspect error evidence"
assert phase(False,False,True)=="connection establishment"
assert phase(True,False,True)=="upstream response"
assert phase(True,True,False)=="inspect progress and delivery"
def retry_allowed(method,safe_contract,ambiguous_write):
    if ambiguous_write:return safe_contract
    return method in {"GET","HEAD","PUT","DELETE","OPTIONS","TRACE"} or safe_contract
assert retry_allowed("GET",False,False)
assert not retry_allowed("POST",False,True)
assert retry_allowed("POST",True,True)
print("9 synthetic prefix, timeout classification and retry-contract assertions passed.")
print("No Nginx, upstream connection or real request used.")
