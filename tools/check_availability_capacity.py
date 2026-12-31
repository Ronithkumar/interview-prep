from math import isclose
zones={"a":2,"b":2,"c":2}
per_replica=100
assert (sum(zones.values())-max(zones.values()))*per_replica==400
print("PASS one-zone-loss capacity 400 rps; below 500 rps demand")
assert 3**3==27
print("PASS three layers with three attempts each: 27 worst-case downstream attempts")
queue=600; arrival=100; process=150
assert queue/(process-arrival)==12
print("PASS ideal backlog drain 12 seconds")
assert isclose(30*24*60*(1-0.999),43.2)
print("PASS time-based 30-day 99.9% unavailable budget 43.2 min")
assert 9900/10000==0.99
print("PASS request-based success 99% for 9900/10000")
