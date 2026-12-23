"""Fastest run-length decoder.

Reads the single .in file in MAKEFUN_INPUT_DIR (fallback /input), holding
one line of letter/count pairs such as a3b2c1, and writes the decoded
string plus one LF to the same-stem .out file in MAKEFUN_OUTPUT_DIR
(fallback /output).

No regular expressions: loading that module costs more CPU than decoding.
Instead two C-level bytes.translate passes separate the input. One deletes
the digits and maps each letter a-z to its index 0-25. The other turns
letters into spaces, so split() yields the count strings, which map(int)
parses in C. A list comprehension then repeats each letter its count of
times and one join builds the answer. Files go through raw os calls to
skip the buffered-io layer.
"""

from os import O_CREAT, O_RDONLY, O_TRUNC, O_WRONLY, close, environ, listdir, open, read, write


def main():
    in_dir = environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = listdir(in_dir)[0]

    fd = open(in_dir + "/" + name, O_RDONLY)
    # The largest input is 100000 pairs of a letter plus a 7-digit count,
    # plus the LF: 800001 bytes, so one read of 1 MiB always gets it all.
    data = read(fd, 1048576)
    close(fd)

    letters = data.translate(
        bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz", bytes(range(26))),
        b"0123456789\n",
    )
    counts = map(
        int,
        data.translate(
            bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz\n", b" " * 27)
        ).split(),
    )
    singles = (
        b"a", b"b", b"c", b"d", b"e", b"f", b"g", b"h", b"i", b"j",
        b"k", b"l", b"m", b"n", b"o", b"p", b"q", b"r", b"s", b"t",
        b"u", b"v", b"w", b"x", b"y", b"z",
    )
    parts = [singles[letter] * count for letter, count in zip(letters, counts)]
    parts.append(b"\n")
    out = b"".join(parts)

    fd = open(out_dir + "/" + name[:-3] + ".out", O_WRONLY | O_CREAT | O_TRUNC, 0o666)
    written = write(fd, out)
    while written < len(out):
        written += write(fd, out[written:])
    close(fd)


main()
