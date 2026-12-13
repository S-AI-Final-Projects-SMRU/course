"""Inclusive rectangular teaching geofence with invalid-data error and recovery.

Note: This rectangular bounding-box fixture (latitude [10, 20], longitude [70, 80])
is a teaching example only, NOT a spherical-distance (great-circle/geodesic) model.
"""

import argparse
import math

LAT_MIN, LAT_MAX = 10.0, 20.0
LON_MIN, LON_MAX = 70.0, 80.0
MODEL_KIND = "rectangular_teaching_fixture_not_spherical"


def validate_coordinate(lat, lon):
    """Validate coordinate order (lat, lon), presence, and physical range."""
    for name, value in (("latitude", lat), ("longitude", lon)):
        if value is None:
            raise ValueError(f"Missing {name}: coordinate value cannot be None.")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"Invalid {name} {value!r}: expected int or float.")
        if not math.isfinite(value):
            raise ValueError(f"Invalid {name} {value!r}: must be finite.")

    if not (-90.0 <= lat <= 90.0):
        raise ValueError(f"Invalid latitude {lat}: must be within [-90, 90].")
    if not (-180.0 <= lon <= 180.0):
        raise ValueError(f"Invalid longitude {lon}: must be within [-180, 180].")


def classify_geofence(lat, lon):
    """Classify (lat, lon) against inclusive rectangular bounds [10, 20] x [70, 80]."""
    validate_coordinate(lat, lon)
    inside = LAT_MIN <= lat <= LAT_MAX and LON_MIN <= lon <= LON_MAX
    return "inside" if inside else "outside"


def process_coordinate_stream(records):
    """Classify a stream of records, isolating errors and recovering on valid inputs."""
    results = []
    for record in records:
        record_id = record["record_id"]
        lat = record.get("lat")
        lon = record.get("lon")
        try:
            classification = classify_geofence(lat, lon)
            results.append(
                {
                    "record_id": record_id,
                    "coords": (lat, lon),
                    "status": classification,
                    "error": None,
                    "recovered": False,
                }
            )
        except (TypeError, ValueError) as exc:
            results.append(
                {
                    "record_id": record_id,
                    "coords": (lat, lon),
                    "status": "rejected",
                    "error": str(exc),
                    "recovered": False,
                }
            )

    seen_error = False
    for entry in results:
        if entry["status"] == "rejected":
            seen_error = True
        elif seen_error:
            entry["recovered"] = True
            seen_error = False
    return results


def get_scenarios():
    """Return normal, boundary, outside, invalid-latitude, missing, and recovery fixtures."""
    return (
        {"record_id": "normal_inside", "lat": 15, "lon": 75, "expected_status": "inside"},
        {"record_id": "boundary_corner", "lat": 10, "lon": 70, "expected_status": "inside"},
        {"record_id": "outside_north", "lat": 21, "lon": 75, "expected_status": "outside"},
        {"record_id": "invalid_latitude", "lat": 100, "lon": 75, "expected_status": "rejected"},
        {"record_id": "missing_latitude", "lat": None, "lon": 75, "expected_status": "rejected"},
        {"record_id": "recovery_valid", "lat": 15, "lon": 75, "expected_status": "inside"},
    )


def main(argv=None):
    """Run local rectangular geofence fixtures (simulated local data stream)."""
    parser = argparse.ArgumentParser(
        description="Inclusive rectangular geofence [10,20]x[70,80] with failure/recovery."
    )
    parser.add_argument(
        "--scenario",
        choices=[
            "all",
            "normal_inside",
            "boundary_corner",
            "outside_north",
            "invalid_latitude",
            "missing_latitude",
            "recovery_valid",
        ],
        default="all",
        help="Run all scenarios (showing error + recovery) or one specific record.",
    )
    args = parser.parse_args(argv)

    all_records = get_scenarios()
    selected = (
        all_records
        if args.scenario == "all"
        else tuple(r for r in all_records if r["record_id"] == args.scenario)
    )

    for row in process_coordinate_stream(selected):
        if row["status"] == "rejected":
            print(
                f"{row['record_id']} (simulated rectangular fixture): coords={row['coords']} -> "
                f"status=rejected, error={row['error']}"
            )
        else:
            suffix = ", recovered_after_error=True" if row["recovered"] else ""
            print(
                f"{row['record_id']} (simulated rectangular fixture): coords={row['coords']} -> "
                f"status={row['status']}{suffix}"
            )


if __name__ == "__main__":
    main()
