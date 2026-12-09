def page(items, number, size):
    start = (number - 1) * size
    return items[start:start + size] if start + size <= len(items) else []
