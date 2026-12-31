"""Synthetic monitoring arithmetic and evidence examples; not a PromQL evaluator."""
def counter_increase(samples):
    total=0
    for a,b in zip(samples,samples[1:]):
        total += b-a if b>=a else b
    return total
assert counter_increase([10,20,35])==25
assert counter_increase([90,100,4,7])==17
assert counter_increase([0,0,0])==0
def error_ratio(errors,total):
    return None if total==0 else errors/total
assert error_ratio(2,100)==.02
assert error_ratio(0,0) is None
# Weighted fleet ratio, not mean of instance rates.
assert error_ratio(10+1,100+10)==.1
assert error_ratio(10+0,100+900)==.01
def telemetry_state(scrape_result, errors, requests):
    if scrape_result is None or errors is None or requests is None:
        return "no telemetry"
    if scrape_result==0:
        return "scrape failed"
    if requests==0:
        return "no traffic"
    return "measured"
assert telemetry_state(None,None,None)=="no telemetry"
assert telemetry_state(0,0,0)=="scrape failed"
assert telemetry_state(1,0,0)=="no traffic"
assert telemetry_state(1,0,20)=="measured"
print("11 offline counter, weighted ratio and telemetry-state assertions passed.")
print("No Prometheus query engine, exporter, alert or receiver contacted.")
