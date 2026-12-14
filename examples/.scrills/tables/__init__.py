"""Small CSV lookups and exports. No files are opened on import."""

import csv


def index(path, key):
    """Read all rows, rejecting ambiguous headers, malformed rows and duplicate keys."""
    result = {}
    with open(path, encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        header = reader.fieldnames or []
        if key not in header or len(set(header)) != len(header):
            raise ValueError(f"{path}: expected unique columns including {key!r}")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path}:{reader.line_num}: wrong number of fields")
            value = row[key]
            if not value or value in result:
                raise ValueError(f"{path}:{reader.line_num}: empty or duplicate {key}: {value!r}")
            result[value] = row
    return result


def write(rows, columns, stream):
    """Write the selected columns of every row, including a header."""
    writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
