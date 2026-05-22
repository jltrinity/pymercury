from getpass import getpass
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.shared.passwords import encode_password


def main() -> int:
    password = sys.argv[1] if len(sys.argv) > 1 else getpass("Password: ")
    if not password:
        print("Password cannot be empty.", file=sys.stderr)
        return 1
    print(encode_password(password))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
