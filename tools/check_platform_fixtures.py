"""Offline synthetic platform workflow exercises; no network, cluster, cloud, or credentials."""
from statistics import median

class Requests:
    def __init__(self):
        self._items={}
    def request(self,key,spec):
        if key in self._items:
            old_spec,result=self._items[key]
            if spec!=old_spec:
                raise ValueError("conflicting request")
            return result
        result=f"fixture-resource-{len(self._items)+1}"
        self._items[key]=(spec,result)
        return result

def eligible(team,namespace,requested_cpu,quota_cpu,used_cpu):
    # Toy model only: actual enforcement must use trusted identity and policy.
    return (team==namespace and requested_cpu>0
            and quota_cpu>=0 and used_cpu>=0 and used_cpu+requested_cpu<=quota_cpu)

def completion(rows):
    return sum(1 for _,good in rows if good)/len(rows) if rows else None

def success_median(rows):
    good=[minutes for minutes,ok in rows if ok]
    return median(good) if good else None

def merge_owned(current, old_template,new_template,owned_keys):
    # Toy non-destructive merge; conflicts require human review.
    result=dict(current)
    for k in owned_keys:
        if k in new_template and current.get(k)==old_template.get(k):
            result[k]=new_template[k]
    return result

def main():
    # Lab 1: retries and conflicting intent.
    registry=Requests()
    assert registry.request('r1','small')=='fixture-resource-1'
    assert registry.request('r1','small')=='fixture-resource-1'
    assert registry.request('r2','small')=='fixture-resource-2'
    try:
        registry.request('r1','large')
    except ValueError:
        pass
    else:
        raise AssertionError("conflict not rejected")
    # Lab 2: toy scope and quota boundaries.
    assert eligible('team-a','team-a',2,4,2)
    assert not eligible('team-a','team-b',1,4,0)
    assert not eligible('team-a','team-a',3,4,2)
    assert not eligible('team-a','team-a',0,4,0)
    # Lab 3: adoption does not imply successful/faster completion.
    old=[(10,True),(20,True),(30,True),(40,True)]
    new=[(12,True),(22,True),(5,False),(40,True)]
    assert completion(old)==1
    assert completion(new)==.75
    assert success_median(old)==25
    assert success_median(new)==22
    assert completion([]) is None
    assert success_median([(4,False)]) is None
    # Lab 4: update only non-conflicting owned fixture keys.
    old_template={'base':'v1','port':3000}
    new_template={'base':'v2','port':3100}
    current={'base':'v1','port':8080,'team_note':'custom'}
    updated=merge_owned(current,old_template,new_template,{'base','port'})
    assert updated=={'base':'v2','port':8080,'team_note':'custom'}
    assert current=={'base':'v1','port':8080,'team_note':'custom'}
    print('PASS: 4 synthetic platform labs (16 checks).')

if __name__=='__main__':
    main()
