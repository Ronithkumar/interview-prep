"""Offline DevOps infrastructure capacity decisions, no real workloads."""
def queue_growth(arrival,completion):
    return arrival-completion
def drain_time(backlog,arrival,completion):
    return None if completion<=arrival else backlog/(completion-arrival)
assert queue_growth(500,400)==100
assert drain_time(1200,500,600)==12
assert drain_time(1200,500,500) is None
assert 2*200<500
assert 3*200>=500
print("PASS five fictional queue growth, drain and one-zone-loss capacity assertions.")
print("No application implementation, external services, load generation or infrastructure change.")
