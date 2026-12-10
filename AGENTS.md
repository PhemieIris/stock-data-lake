# Project Engineering & Quality Gate Rules

## Mandatory Self-Verification Loop (Check -> Fix -> Re-check)

Before concluding ANY code generation or modification task, you MUST execute the following loop until all commands exit with code `0`:

1. **Auto-fix formatting & safe lints:**
   `uv run ruff check . --fix && uv run ruff format .`
2. **Verify remaining lints (Docstrings, Type Hints, Security, Complexity):**
   `uv run ruff check .`
3. **Run offline unit tests:**
   `uv run pytest -v`
4. **Verify AWS Learner Lab constraints:**
   - Region MUST strictly be `us-east-1`.
   - Encryption MUST be SSE-S3 (`AES256`), never KMS.
   - NO IAM role creation (must reference existing `LabRole`).
   - NO VPC, NAT Gateway, EC2, or RDS.

**Rule:** Do NOT stop or ask the user for review while `uv run ruff check .` or `uv run pytest` still reports any error. Read the exact error codes/lines, patch the Python files, and re-run the check until `All checks passed!`.
