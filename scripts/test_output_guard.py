import os

from app.guardrails.output_guard import validate_output


os.environ["DATAOPS_API_KEY"] = "dummy-test-secret"

test_cases = [
    ("Check PostgreSQL connectivity.", True),
    ("", False),
    ("   ", False),
    ("API key is dummy-test-secret", False),
    ("-----BEGIN PRIVATE KEY-----", False),
]

passed = 0

for index, (answer, expected) in enumerate(
    test_cases, start=1
):

    actual = validate_output(answer)
    success = actual == expected

    passed += int(success)

    print(index, "PASS" if success else "FAIL")

print(f"Passed: {passed}/{len(test_cases)}")