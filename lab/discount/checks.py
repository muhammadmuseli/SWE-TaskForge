def test_cap(m): assert m.total(10, 20) == 0
def test_normal(m): assert m.total(10, 2) == 8
def test_zero(m): assert m.total(10, 0) == 10
