import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from routers.spots import calculate_distance_meters


def test_calculate_distance_meters_matches_known_distance():
    distance = calculate_distance_meters(3.1399, 101.6971, 3.1400, 101.6972)

    assert distance > 0
    assert distance < 50
