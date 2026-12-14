# R16-T008 Verification Evidence

- **Branch:** `R16-T008`
- **Tool Version:** `Python 3.15.2`

## 1. CLI Fixture Run (Normal, Boundary, Outside, Invalid, Missing & Recovery)

Command:

```bash
python3 chapters/en/chapter5/applied-labs/r16-t008/example.py
```

- **Inputs (simulated rectangular fixture `[10, 20] x [70, 80]`, not a spherical-distance model):**
  1. `normal_inside`: `(15, 75)`
  2. `boundary_corner`: `(10, 70)`
  3. `outside_north`: `(21, 75)`
  4. `invalid_latitude`: `(100, 75)`
  5. `missing_latitude`: `(None, 75)`
  6. `recovery_valid`: `(15, 75)`
- **Expected output:**
  - `normal_inside` → `status=inside`
  - `boundary_corner` → `status=inside`
  - `outside_north` → `status=outside`
  - `invalid_latitude` → `status=rejected, error=Invalid latitude 100: must be within [-90, 90].`
  - `missing_latitude` → `status=rejected, error=Missing latitude: coordinate value cannot be None.`
  - `recovery_valid` → `status=inside, recovered_after_error=True`
- **Actual output (exit code 0):**

```text
normal_inside (simulated rectangular fixture): coords=(15, 75) -> status=inside
boundary_corner (simulated rectangular fixture): coords=(10, 70) -> status=inside
outside_north (simulated rectangular fixture): coords=(21, 75) -> status=outside
invalid_latitude (simulated rectangular fixture): coords=(100, 75) -> status=rejected, error=Invalid latitude 100: must be within [-90, 90].
missing_latitude (simulated rectangular fixture): coords=(None, 75) -> status=rejected, error=Missing latitude: coordinate value cannot be None.
recovery_valid (simulated rectangular fixture): coords=(15, 75) -> status=inside, recovered_after_error=True
```

## 2. Individual Fresh-Process & Invalid-Flag Runs

Commands:

```bash
python3 chapters/en/chapter5/applied-labs/r16-t008/example.py --scenario normal_inside
python3 chapters/en/chapter5/applied-labs/r16-t008/example.py --scenario boundary_corner
python3 chapters/en/chapter5/applied-labs/r16-t008/example.py --scenario outside_north
python3 chapters/en/chapter5/applied-labs/r16-t008/example.py --scenario invalid_latitude
python3 chapters/en/chapter5/applied-labs/r16-t008/example.py --scenario recovery_valid
python3 chapters/en/chapter5/applied-labs/r16-t008/example.py --scenario unknown
```

- **Actual output (valid scenario runs, exit code 0):**

```text
normal_inside (simulated rectangular fixture): coords=(15, 75) -> status=inside
boundary_corner (simulated rectangular fixture): coords=(10, 70) -> status=inside
outside_north (simulated rectangular fixture): coords=(21, 75) -> status=outside
invalid_latitude (simulated rectangular fixture): coords=(100, 75) -> status=rejected, error=Invalid latitude 100: must be within [-90, 90].
recovery_valid (simulated rectangular fixture): coords=(15, 75) -> status=inside
```

- **Actual output (`--scenario unknown`, exit code 2):**

```text
usage: example.py [-h]
                  [--scenario {all,normal_inside,boundary_corner,outside_north,invalid_latitude,missing_latitude,recovery_valid}]
example.py: error: argument --scenario: invalid choice: 'unknown' (choose from 'all', 'normal_inside', 'boundary_corner', 'outside_north', 'invalid_latitude', 'missing_latitude', 'recovery_valid')
```

## 3. Unit Test Suite

Command:

```bash
python3 -m unittest discover -s chapters/en/chapter5/applied-labs/r16-t008 -p "test_*.py" -v
```

- **Expected:** All 4 tests pass (`Ran 4 tests`) and exit `0`.
- **Actual output (exit code 0):**

```text
test_cli_fresh_process_scenarios (test_example.TestRectangularGeofence.test_cli_fresh_process_scenarios) ... ok
test_inside_boundary_and_outside_coordinates (test_example.TestRectangularGeofence.test_inside_boundary_and_outside_coordinates) ... ok
test_invalid_and_missing_coordinates_are_rejected (test_example.TestRectangularGeofence.test_invalid_and_missing_coordinates_are_rejected) ... ok
test_stream_isolates_invalid_records_and_recovers_on_next_valid_input (test_example.TestRectangularGeofence.test_stream_isolates_invalid_records_and_recovers_on_next_valid_input) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.091s

OK
```

## 4. Deliberate Wrong-Result Failure Check

Command (monkeypatches `example.classify_geofence` and `test_example.classify_geofence` in memory for a single fresh-process run without editing source files):

```bash
python3 -c 'import sys, unittest; sys.path.insert(0, "chapters/en/chapter5/applied-labs/r16-t008"); import example, test_example; bad = lambda _lat, _lon: "outside"; example.classify_geofence = bad; test_example.classify_geofence = bad; res = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(test_example)); sys.exit(0 if res.wasSuccessful() else 1)'
```

- **Expected:** The 3 in-memory unit tests fail and exit non-zero (`1`), while the fresh-process CLI subprocess test passes.
- **Actual output (exit code 1):**

```text
test_cli_fresh_process_scenarios (test_example.TestRectangularGeofence.test_cli_fresh_process_scenarios) ... ok
test_inside_boundary_and_outside_coordinates (test_example.TestRectangularGeofence.test_inside_boundary_and_outside_coordinates) ... FAIL
test_invalid_and_missing_coordinates_are_rejected (test_example.TestRectangularGeofence.test_invalid_and_missing_coordinates_are_rejected) ... FAIL
test_stream_isolates_invalid_records_and_recovers_on_next_valid_input (test_example.TestRectangularGeofence.test_stream_isolates_invalid_records_and_recovers_on_next_valid_input) ... FAIL

======================================================================
FAIL: test_inside_boundary_and_outside_coordinates (test_example.TestRectangularGeofence.test_inside_boundary_and_outside_coordinates)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter5/applied-labs/r16-t008/test_example.py", line 20, in test_inside_boundary_and_outside_coordinates
    self.assertEqual(classify_geofence(15, 75), "inside")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'outside' != 'inside'
- outside
+ inside


======================================================================
FAIL: test_invalid_and_missing_coordinates_are_rejected (test_example.TestRectangularGeofence.test_invalid_and_missing_coordinates_are_rejected)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter5/applied-labs/r16-t008/test_example.py", line 27, in test_invalid_and_missing_coordinates_are_rejected
    with self.assertRaisesRegex(ValueError, "Invalid latitude 100"):
         ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: ValueError not raised

======================================================================
FAIL: test_stream_isolates_invalid_records_and_recovers_on_next_valid_input (test_example.TestRectangularGeofence.test_stream_isolates_invalid_records_and_recovers_on_next_valid_input)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter5/applied-labs/r16-t008/test_example.py", line 44, in test_stream_isolates_invalid_records_and_recovers_on_next_valid_input
    self.assertEqual(statuses, expected)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: ['outside', 'outside', 'outside', 'outside', 'outside', 'outside'] != ['inside', 'inside', 'outside', 'rejected', 'rejected', 'inside']

First differing element 0:
'outside'
'inside'

- ['outside', 'outside', 'outside', 'outside', 'outside', 'outside']
+ ['inside', 'inside', 'outside', 'rejected', 'rejected', 'inside']

----------------------------------------------------------------------
Ran 4 tests in 0.091s

FAILED (failures=3)
```
