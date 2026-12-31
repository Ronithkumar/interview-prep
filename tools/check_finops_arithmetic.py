from decimal import Decimal as D
old=D(100)/D(1000); new=D(150)/D(3000)
assert new==old/2
print("PASS cost per successful request 0.10 -> 0.05 fictional units despite higher total")
assert D(6)/D(8)==D("0.75")
print("PASS synthetic commitment utilization 75%")
assert D(4)/D(10)==D("0.4")
print("PASS synthetic eligible usage coverage 40%")
base=D(100); new_usage=D(80); new_rate=D("0.8")
assert (base-new_usage)+(new_usage-new_usage*new_rate)==D(36)
print("PASS separate consumption and rate savings total 36 fictional units")
fixed=D(30); processing=D(50); transfer=D(10)
assert fixed+processing+transfer==D(90)
print("PASS sample NAT total 90 fictional units; not AWS pricing")
