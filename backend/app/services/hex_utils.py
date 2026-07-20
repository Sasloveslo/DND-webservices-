import math

def hex_to_pixel(q: int, r: int, size: float = 30.0):
    x = size * (math.sqrt(3) * q + math.sqrt(3) / 2 * r)
    y = size * (3 / 2 * r)
    return x, y

def hex_distance(q1: int, r1: int, q2: int, r2: int) -> int:
    return (abs(q1 - q2) + abs(r1 - r2) + abs((-q1-r1) - (-q2-r2))) // 2
