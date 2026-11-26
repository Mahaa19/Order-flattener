"""Part D: read a file, call the transformer, write a file."""
import sys, json
from decimal import Decimal
from pathlib import Path
from .transform import OrderError, order_to_rows

def main(argv: list[str] | None = None) -> int:
    """Usage: flatten-order INPUT.json OUTPUT.json

    Read INPUT.json, convert it with order_to_rows, and write OUTPUT.json as a
    JSON array of rows. Write Decimal values as strings (e.g. "630.45").

    Return 0 on success. On a bad argument count, a missing/unreadable file,
    invalid JSON or an OrderError, print one clear message to stderr and return 1.
    Never show a traceback to the user.
    """
    args = sys.argv[1:] if argv is None else argv
    if len(args) !=2:
        print("Usage: flatten-order INPUT.json OUTPUT.json", file=sys.stderr)
        return 1
        
    input_path = Path(args[0])
    output_path = Path(args[1])
    try:

        input_text = input_path.read_text(encoding="utf-8")
        order = json.loads(input_text)
        rows = order_to_rows(order)

        output_text = json.dumps(rows, indent=2, default=lambda value: str(value) if isinstance(value, Decimal) else value)
        output_path.write_text(output_text, encoding="utf-8")
        return 0
    
    except(OSError, json.JSONDecodeError, OrderError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
if __name__ == "__main__":
    raise SystemExit(main())
