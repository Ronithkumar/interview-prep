"""Offline Route 53/CloudFront reasoning fixtures, not service implementation."""
from fnmatch import fnmatchcase

def resolver_answer(old,new,previous_expiry,now):
    # Simplified resolver retaining a positive answer until its prior TTL expires.
    return old if now<previous_expiry else new

def failover(primary_healthy, secondary_healthy):
    # Ordinary Route 53 primary/secondary records both have health checks.
    if primary_healthy or not secondary_healthy:
        return "primary"
    return "secondary"

def match_behavior(path,ordered,default):
    # Only simple glob fixture; not full CloudFront path normalization or matching.
    return next((target for pattern,target in ordered if fnmatchcase(path,pattern)),default)

def cache_key(path,params,key_fields):
    return (path,tuple((k,params.get(k)) for k in sorted(key_fields)))

def ttl_for_no_store(minimum_ttl):
    return minimum_ttl if minimum_ttl>0 else 0

def origin_group_can_try_secondary(method,configured_failure):
    return configured_failure and method in {"GET","HEAD","OPTIONS"}

def choose_release_path(manifest,available):
    return "compatible" if all(path in available for path in manifest) else "asset missing"

def cloudfront_alias_apex(record,target_supported):
    return record=="ALIAS" and target_supported

behaviors=[("/api/*","api-origin"),("/*","static-origin")]
cases=[
("prior DNS answer remains",resolver_answer("old","new",300,120),"old"),
("DNS answer after old TTL",resolver_answer("old","new",300,301),"new"),
("healthy primary",failover(True,True),"primary"),
("healthy secondary",failover(False,True),"secondary"),
("both unhealthy primary returned",failover(False,False),"primary"),
("ordered API first",match_behavior("/api/users",behaviors,"default"),"api-origin"),
("broad behavior shadows API",match_behavior("/api/users",list(reversed(behaviors)),"default"),"static-origin"),
("tracking query omitted",cache_key("/assets/app.js",{"lang":"en","utm":"a"},["lang"])==cache_key("/assets/app.js",{"lang":"en","utm":"b"},["lang"]),True),
("content input varies",cache_key("/assets/app.js",{"lang":"en"},["lang"])!=cache_key("/assets/app.js",{"lang":"hi"},["lang"]),True),
("nonzero min TTL despite no-store",ttl_for_no_store(60),60),
("zero min TTL no-store",ttl_for_no_store(0),0),
("GET failover eligible",origin_group_can_try_secondary("GET",True),True),
("POST failover not eligible",origin_group_can_try_secondary("POST",True),False),
("old HTML kept compatible",choose_release_path(["app.v1.js"],{"app.v1.js","app.v2.js"}),"compatible"),
("old HTML broken when asset removed",choose_release_path(["app.v1.js"],{"app.v2.js"}),"asset missing"),
("apex alias supported",cloudfront_alias_apex("ALIAS",True),True),
("apex CNAME invalid",cloudfront_alias_apex("CNAME",True),False)]
for label,actual,expected in cases:
    assert actual==expected,(label,actual,expected)
    print(f"{label}: {actual}")
print(f"{len(cases)} offline assertions passed.")
