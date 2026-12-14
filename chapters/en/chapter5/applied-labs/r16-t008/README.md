# R16-T008: Rectangular Geofence Membership, Failure & Recovery (Applied Lab)

Minimal local Python example extending [End-of-chapter quiz](../../8.mdx).

## Concept Mapping

| Public symbol | Role in the Chapter 5 lesson |
| --- | --- |
| `validate_coordinate` | Enforces `(lat, lon)` order, non-missing values, finite numbers, and physical bounds |
| `classify_geofence` | Inclusive rectangular check (`10 <= lat <= 20` and `70 <= lon <= 80`) |
| `process_coordinate_stream` | Isolates invalid/missing records with an error explanation and recovers on the next valid record |
| `get_scenarios` | Normal, boundary, outside, invalid-latitude (`100`), missing (`None`), and recovery fixtures |

## Fixtures & Expected Outcomes

| Record ID | Coordinates `(lat, lon)` | Expected Status |
| --- | --- | --- |
| `normal_inside` | `(15, 75)` | `inside` |
| `boundary_corner` | `(10, 70)` | `inside` (inclusive boundary) |
| `outside_north` | `(21, 75)` | `outside` |
| `invalid_latitude` | `(100, 75)` | `rejected` (`Invalid latitude 100: must be within [-90, 90].`) |
| `missing_latitude` | `(None, 75)` | `rejected` (`Missing latitude: coordinate value cannot be None.`) |
| `recovery_valid` | `(15, 75)` | `inside` (`recovered_after_error=True`) |

## Run Locally (Simulated Rectangular Fixture)

```bash
python3 chapters/en/chapter5/applied-labs/r16-t008/example.py
```

Run a single record:

```bash
python3 chapters/en/chapter5/applied-labs/r16-t008/example.py --scenario normal_inside
python3 chapters/en/chapter5/applied-labs/r16-t008/example.py --scenario invalid_latitude
```

## Run Tests

```bash
python3 -m unittest discover -s chapters/en/chapter5/applied-labs/r16-t008 -p "test_*.py"
```

## Scope and Limitations

- **Not a spherical-distance model:** Uses flat inclusive rectangular bounds (`latitude [10, 20]`, `longitude [70, 80]`), not great-circle/Haversine or geodesic distance.
- Uses static local fixtures and Python standard library only; does not query GPS hardware, live mapping APIs, or Hub datasets.
