import argparse
import getpass
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.services import auth_service
from src.services.contracts import AuthenticationError, InputValidationError


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Reset a NutriVision AI account password through SQLite."
    )
    parser.add_argument("email", help="Normalized account email")
    args = parser.parse_args()

    new_password = getpass.getpass("New password: ")
    confirm = getpass.getpass("Confirm new password: ")
    if new_password != confirm:
        print("Passwords do not match.")
        return 1

    try:
        auth_service.reset_password(args.email, new_password)
    except (AuthenticationError, InputValidationError) as exc:
        print(str(exc))
        return 1

    print("Password reset successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
