"""CSV column count by the brief's scanner.

Reads the only file in the input directory (/input/<id>.in, or
$MAKEFUN_INPUT_DIR) and writes /output/<id>.out (or
$MAKEFUN_OUTPUT_DIR/<id>.out): one decimal field count per input
line, each followed by an LF.

Scanner: a double-quote toggles the in-quotes flag, except that a
doubled double-quote inside quotes is one literal quote and leaves
the flag on.  A comma while the flag is off ends a field, so the
field count is one more than the number of outside-quote commas;
an empty line has one field.

Why parity works: the doubled-quote exception consumes two
adjacent quotes and leaves the flag unchanged, which is exactly
what toggling twice does -- and no comma can sit between two
adjacent quotes.  So a comma is outside quotes precisely when an
even number of double-quotes precede it on its line.  Splitting a
line at its double-quotes therefore puts the outside-quote text in
the even-indexed pieces (0, 2, 4, ...), and the answer is one plus
the commas in those pieces.

Everything is done on raw bytes.  Only U+002C (comma) and U+0022
(double-quote) mean anything, and in UTF-8 those ASCII bytes never
occur inside a multi-byte character, so other scripts' commas and
quotation marks, a byte-order mark, NULs and control characters
are inert.  Lines end at LF (0x0A) and nowhere else: splitting the
file bytes on b"\\n" keeps vertical tabs, form feeds, U+0085,
U+2028 and U+2029 inside their lines, unlike str.splitlines.
"""

import os


def count_fields(line):
    """Field count of one line (bytes, without its LF)."""
    if b'"' not in line:
        # Fast path: no quoted section can hide a comma.
        return 1 + line.count(b",")
    if b"," not in line:
        # Fast path: no comma can be a boundary.
        return 1
    pieces = line.split(b'"')
    outside_commas = 0
    # Even-indexed pieces are outside quotes.  Indexing by twos
    # avoids copying half the list on lines with tens of thousands
    # of double-quotes.
    for index in range(0, len(pieces), 2):
        outside_commas += pieces[index].count(b",")
    return 1 + outside_commas


def solve(data):
    """Answer bytes for the whole input file's bytes."""
    if not data:
        return b""
    lines = data.split(b"\n")
    if data.endswith(b"\n"):
        # The trailing LF ends the last line; the empty piece after
        # it is not a further line.  A file whose last line is
        # empty ends in two LFs and keeps that empty line here.
        lines.pop()
    answers = []
    append = answers.append
    count = count_fields
    for line in lines:
        if not line:
            append("1")
        else:
            append(str(count(line)))
    return ("\n".join(answers) + "\n").encode("ascii")


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(os.listdir(input_dir))
    input_name = None
    for name in names:
        if name.endswith(".in"):
            input_name = name
            break
    if input_name is None:
        input_name = names[0]
    with open(os.path.join(input_dir, input_name), "rb") as handle:
        data = handle.read()
    if input_name.endswith(".in"):
        output_name = input_name[:-3] + ".out"
    else:
        output_name = input_name + ".out"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, output_name)
    with open(output_path, "wb") as handle:
        handle.write(solve(data))
    try:
        os.chmod(output_path, 0o644)
    except PermissionError:
        pass


if __name__ == "__main__":
    main()
