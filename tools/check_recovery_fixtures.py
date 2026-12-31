"""Synthetic offline recovery exercises. No network, external dependencies, cloud resources or live data."""
from datetime import datetime, timedelta, timezone
from hashlib import sha256

def minute_gap(later, earlier):
    if not (later.tzinfo and earlier.tzinfo):
        raise ValueError("use timezone-aware timestamps")
    if later < earlier:
        raise ValueError("invalid event order")
    return (later-earlier).total_seconds()/60

def last_usable(points, failure_time):
    # (timestamp, complete, restored_and_validated, in_required_failure_domain)
    eligible = [
        stamp for stamp, complete, validated, independent in points
        if stamp <= failure_time and complete and validated and independent
    ]
    return max(eligible, default=None)

def integrity(expected_digest, payload):
    return sha256(payload).hexdigest() == expected_digest

def valid_records(records, objects):
    # Toy invariant: one record per ID, every object reference exists, nonnegative totals.
    ids = [r[0] for r in records]
    return len(ids) == len(set(ids)) and all(
        obj in objects and amount >= 0 for _, obj, amount in records
    )

def test():
    utc=timezone.utc
    t=datetime(2026,12,31,10,0,tzinfo=utc)
    # Lab 1: distinguish recovery point and actual service acceptance.
    assert minute_gap(t,t-timedelta(minutes=8)) == 8
    assert minute_gap(t+timedelta(minutes=28),t) == 28
    assert minute_gap(t+timedelta(minutes=28),t) <= 30
    assert minute_gap(t,t-timedelta(minutes=8)) > 5
    # Lab 2: unavailable, unfinished or invalid points don't count.
    points=[(t-timedelta(minutes=30),True,True,True),
            (t-timedelta(minutes=10),True,True,False),
            (t-timedelta(minutes=5),False,False,True),
            (t-timedelta(minutes=2),True,False,True)]
    assert last_usable(points,t) == t-timedelta(minutes=30)
    assert last_usable([],t) is None
    assert last_usable(points+[(t+timedelta(minutes=1),True,True,True)],t) == t-timedelta(minutes=30)
    assert last_usable(points+[(t-timedelta(minutes=1),True,True,True)],t) == t-timedelta(minutes=1)
    # Lab 3: bytes matching a digest does not prove semantic integrity.
    payload=b'synthetic recovery record'
    digest=sha256(payload).hexdigest()
    assert integrity(digest,payload)
    assert not integrity(digest,b'changed fixture')
    assert not integrity(digest,'different fixture'.encode())
    # Lab 4: cross-store and record invariants expose same-count faults.
    good=[('q1','o1',10),('q2','o2',20)]
    objects={'o1','o2'}
    assert valid_records(good,objects)
    assert not valid_records([('q1','o1',10),('q1','o2',20)],objects)
    assert not valid_records([('q1','o1',10),('q2','missing',20)],objects)
    assert not valid_records([('q1','o1',10),('q2','o2',-1)],objects)
    print('PASS: 4 synthetic recovery labs (15 assertions).')

if __name__ == '__main__':
    test()
