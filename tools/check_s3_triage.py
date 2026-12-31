"""Synthetic S3 interview reasoning fixtures; no AWS API/CLI or external calls."""
def read_result(key_exists, can_list, can_read, kms_ok=True):
    # Simplified GET status illustration, not full AWS policy evaluator.
    if not key_exists:
        return 404 if can_list else 403
    if not can_read or not kms_ok:
        return 403
    return 200

def object_allowed(key, prefix):
    return key.startswith(prefix + "/")

def current_state(history):
    return "hidden by current delete marker" if history[0]["delete"] else history[0]["version"]

def recoverable_versions(history):
    return [x["version"] for x in history if not x["delete"] and not x.get("expired")]

def archive_hint(storage_class, restored):
    if storage_class in {"GLACIER", "DEEP_ARCHIVE"} and not restored:
        return "restore required"
    return "normal read path subject to access"

def url_valid_until(url_expiry, session_expiry):
    return min(url_expiry, session_expiry)

def newer_same_key(previous, incoming):
    # Use sequencer only for comparable supported events for the same object key.
    if previous[0] != incoming[0]:
        return "different key"
    return int(incoming[1],16)>int(previous[1],16)

history=[{"version":"dm2","delete":True},{"version":"v2","delete":False},
         {"version":"v1","delete":False,"expired":True}]
cases=[
("allowed object",read_result(True,True,True),200),
("list but no read",read_result(True,True,False),403),
("missing with list",read_result(False,True,False),404),
("missing without list",read_result(False,False,False),403),
("KMS denied",read_result(True,True,True,False),403),
("correct prefix",object_allowed("reports/jan.csv","reports"),True),
("similar prefix denied",object_allowed("reports-old/jan.csv","reports"),False),
("case-sensitive key prefix",object_allowed("Reports/jan.csv","reports"),False),
("delete marker state",current_state(history),"hidden by current delete marker"),
("prior available version",recoverable_versions(history),["v2"]),
("archive restore",archive_hint("DEEP_ARCHIVE",False),"restore required"),
("instant archive not restore",archive_hint("GLACIER_IR",False),"normal read path subject to access"),
("restored flexible archive",archive_hint("GLACIER",True),"normal read path subject to access"),
("temporary session bounds URL",url_valid_until(120,60),60),
("same-key sequencer increases",newer_same_key(("a","0F"),("a","10")),True),
("duplicate event not newer",newer_same_key(("a","10"),("a","10")),False),
("sequencers across keys invalid",newer_same_key(("a","10"),("b","20")),"different key")]
for name,actual,expected in cases:
    assert actual==expected,(name,actual,expected)
    print(f"{name}: {actual}")
print(f"{len(cases)} offline assertions passed.")
