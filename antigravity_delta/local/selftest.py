import midv as m
assert m.digest(m.LM)==m.PIN
assert not m.check_numbers({'metric':['forbidden']})
assert m.check_numbers(m.width_summary([[(('a',.9,.1),('b',.95,.2))]*2]*3))
assert m.weights(m.np.ones(20)).sum()==m.np.float64(4.) or abs(m.weights(m.np.ones(20)).sum()-4)<1e-10
assert sum(m.read(m.LM)['enrollment']['eligible_by_type'].values())==778
assert m.np.isclose(m.weights(m.np.array([3,3,1])).max(),.5)
print('Private operator self-test passed')
