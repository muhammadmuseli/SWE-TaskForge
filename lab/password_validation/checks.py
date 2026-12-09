def test_missing_number(module):
    assert not module.validate_password('Password')

def test_missing_uppercase(module):
    assert not module.validate_password('password123')

def test_missing_lowercase(module):
    assert not module.validate_password('PASSWORD123')

def test_contains_spaces(module):
    assert not module.validate_password('Pass word123')

def test_valid_password(module):
    assert module.validate_password('Password123')

def test_short_password(module):
    assert not module.validate_password('Ab1')
