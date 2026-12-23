"""Fastest run-length decoder.

Reads the single .in file in MAKEFUN_INPUT_DIR (fallback /input), holding
one line of letter/count pairs such as a3b2c1, and writes the decoded
string plus one LF to the same-stem .out file in MAKEFUN_OUTPUT_DIR
(fallback /output).

No regular expressions: loading that module costs more CPU than decoding.
Instead two C-level bytes.translate passes separate the input. One deletes
the digits and maps each letter a-z to its index 0-25. The other turns
letters into spaces, so split() yields the count strings. On large inputs
those strings go through a dict preloaded with the one-digit counts, and
runs of up to 15 copies of each letter are prebuilt, so the list
comprehension mostly does lookups instead of an int parse and a bytes
multiplication per pair. Small inputs skip both caches, whose setup would
cost more than they save, and use map(int) plus direct multiplication.
One join builds the answer, and files go through raw os calls to skip
the buffered-io layer.
"""

from os import O_CREAT, O_RDONLY, O_TRUNC, O_WRONLY, close, environ, listdir, open, read, write


class Counts(dict):
    """Count strings mapped to ints, caching each distinct string parsed.

    Preloaded with the one-digit counts, which are nearly all of them on
    large inputs, so parsing a count is usually one dict lookup instead
    of an int() call. A multi-digit count is parsed on first sight and
    then served from the cache like the rest.
    """

    def __missing__(self, key):
        value = int(key)
        self[key] = value
        return value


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
    count_strings = data.translate(
        bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz\n", b" " * 27)
    ).split()
    singles = (
        b"a", b"b", b"c", b"d", b"e", b"f", b"g", b"h", b"i", b"j",
        b"k", b"l", b"m", b"n", b"o", b"p", b"q", b"r", b"s", b"t",
        b"u", b"v", b"w", b"x", b"y", b"z",
    )
    if len(data) > 4096:
        # Thousands of pairs: the caches below pay for their setup many
        # times over. Counts come from the preloaded dict, and a run of
        # up to 15 copies of a letter is a lookup in a prebuilt tuple
        # instead of a fresh bytes multiplication per pair.
        counts = map(
            Counts(
                {
                    b"0": 0, b"1": 1, b"2": 2, b"3": 3, b"4": 4,
                    b"5": 5, b"6": 6, b"7": 7, b"8": 8, b"9": 9,
                }
            ).__getitem__,
            count_strings,
        )
        runs = [tuple(map(single.__mul__, range(16))) for single in singles]
        parts = [
            runs[letter][count] if count < 16 else singles[letter] * count
            for letter, count in zip(letters, counts)
        ]
    else:
        # Few pairs: cache setup would cost more than it saves, so parse
        # with map(int) and multiply directly.
        parts = [
            singles[letter] * count
            for letter, count in zip(letters, map(int, count_strings))
        ]
    parts.append(b"\n")
    out = b"".join(parts)

    fd = open(out_dir + "/" + name[:-3] + ".out", O_WRONLY | O_CREAT | O_TRUNC, 0o666)
    written = write(fd, out)
    while written < len(out):
        written += write(fd, out[written:])
    close(fd)


main()
