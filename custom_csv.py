"""
custom_csv.py

A small custom CSV reader and writer built from scratch.
Reader is implemented as an iterator and parses character-by-character
with a simple state machine to support quoted fields, escaped quotes,
embedded newlines, and streaming behavior.

This version fixes a recursion bug in the peek implementation by using
a one-character lookahead buffer instead of creating chained generators.
"""

from typing import List, TextIO, Iterator, Optional


class CustomCsvReader:
    """
    Custom CSV reader that yields rows (lists of strings) one at a time.

    Args:
        fh: An open text file object (must be opened in text mode, e.g., 'r', encoding='utf-8').
        delimiter: Field delimiter (default ',').
        quotechar: Quote character (default '"').
        bufsize: Number of characters to read at a time from the file.
    """

    def __init__(
        self,
        fh: TextIO,
        delimiter: str = ",",
        quotechar: str = '"',
        bufsize: int = 8192,
    ):
        if not hasattr(fh, "read"):
            raise TypeError("fh must be a file-like object with a read() method")
        self.fh = fh
        self.delimiter = delimiter
        self.quotechar = quotechar
        self.bufsize = bufsize
        self._char_iter = self._fill_iter()
        self._lookahead: Optional[str] = None  # one-char lookahead buffer

    def __iter__(self) -> Iterator[List[str]]:
        return self

    def __next__(self) -> List[str]:
        row: List[str] = []
        field_chars: List[str] = []
        in_quotes = False

        while True:
            ch = self._next_char()
            if ch is None:
                # EOF: commit final field/row if present
                if field_chars or row:
                    row.append("".join(field_chars))
                    return row
                raise StopIteration

            if in_quotes:
                if ch == self.quotechar:
                    # Could be escaped quote: lookahead for another quote
                    next_ch = self._peek_char()
                    if next_ch == self.quotechar:
                        # consume the second quote and add one quote to field
                        _ = self._next_char()
                        field_chars.append(self.quotechar)
                    else:
                        # end of quoted field
                        in_quotes = False
                else:
                    field_chars.append(ch)
            else:
                if ch == self.quotechar:
                    # begin quoted field (we allow quoted fields at field start)
                    in_quotes = True
                elif ch == self.delimiter:
                    # end current field
                    row.append("".join(field_chars))
                    field_chars = []
                elif ch == "\n":
                    # end record
                    row.append("".join(field_chars))
                    return row
                elif ch == "\r":
                    # handle CRLF: if next is \n consume it, then end record
                    next_ch = self._peek_char()
                    if next_ch == "\n":
                        _ = self._next_char()
                    row.append("".join(field_chars))
                    return row
                else:
                    field_chars.append(ch)

    def _fill_iter(self):
        """
        Internal generator that yields characters from the file in chunks.
        """
        while True:
            chunk = self.fh.read(self.bufsize)
            if chunk == "" or chunk is None:
                return
            for c in chunk:
                yield c

    def _next_char(self) -> Optional[str]:
        """
        Return next character, using the lookahead buffer if present.
        """
        if self._lookahead is not None:
            c = self._lookahead
            self._lookahead = None
            return c
        try:
            return next(self._char_iter)
        except StopIteration:
            return None

    def _peek_char(self) -> Optional[str]:
        """
        Peek the next character without consuming it.
        Uses a one-character buffer to avoid complex generator chaining.
        """
        if self._lookahead is not None:
            return self._lookahead
        try:
            c = next(self._char_iter)
            self._lookahead = c
            return c
        except StopIteration:
            return None


class CustomCsvWriter:
    """
    Custom CSV writer that writes rows (lists of strings) to a file in CSV format.

    Args:
        fh: An open text file object in write mode (e.g., 'w', encoding='utf-8').
        delimiter: Field delimiter (default ',').
        quotechar: Quote character (default '"').
        lineterminator: Line terminator used to end lines (default '\n').
    """

    def __init__(
        self,
        fh: TextIO,
        delimiter: str = ",",
        quotechar: str = '"',
        lineterminator: str = "\n",
    ):
        if not hasattr(fh, "write"):
            raise TypeError("fh must be a file-like object with a write() method")
        self.fh = fh
        self.delimiter = delimiter
        self.quotechar = quotechar
        self.lineterminator = lineterminator

    def _needs_quoting(self, field: Optional[str]) -> bool:
        """
        Determine if a field needs quoting (contains delimiter, quote, or newline).
        None is treated as empty string.
        """
        if field is None:
            return False
        return (
            self.delimiter in field
            or self.quotechar in field
            or "\n" in field
            or "\r" in field
        )

    def _escape_and_quote(self, field: Optional[str]) -> str:
        """
        Escape internal quotes by doubling them, then wrap the field in quotes.
        """
        if field is None:
            field = ""
        escaped = field.replace(self.quotechar, self.quotechar + self.quotechar)
        return f"{self.quotechar}{escaped}{self.quotechar}"

    def writerow(self, row: List[Optional[str]]) -> None:
        """
        Write a single row (list of strings) to the underlying file object.
        """
        out_fields: List[str] = []
        for field in row:
            if field is None:
                field = ""
            if self._needs_quoting(field):
                out_fields.append(self._escape_and_quote(field))
            else:
                out_fields.append(field)
        line = self.delimiter.join(out_fields) + self.lineterminator
        self.fh.write(line)

    def writerows(self, rows: List[List[Optional[str]]]) -> None:
        """
        Write multiple rows.
        """
        for r in rows:
            self.writerow(r)
