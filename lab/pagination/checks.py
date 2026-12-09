def test_last_page(m): assert m.page([1,2,3], 2, 2) == [3]
def test_first_page(m): assert m.page([1,2,3], 1, 2) == [1,2]
def test_empty(m): assert m.page([], 1, 2) == []
