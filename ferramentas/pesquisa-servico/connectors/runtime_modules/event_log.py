"""Read append-only JSONL events without treating Unicode text as framing."""
import json
from pathlib import Path


class EventLogReader:
    def __init__(self, path):
        self.path = Path(path)
        self.offset = 0

    def read_pending(self):
        try:
            source = self.path.open('rb')
        except FileNotFoundError:
            return []
        out = []
        with source:
            source.seek(self.offset)
            while True:
                line = source.readline()
                # A writer may still be appending this record (even mid UTF-8).
                # Keep its starting offset and retry on the next poll.
                if not line.endswith(b'\n'):
                    break
                self.offset = source.tell()
                try:
                    event = json.loads(line)
                except (ValueError, UnicodeError):
                    continue
                if isinstance(event, dict) and isinstance(event.get('seq'), int):
                    out.append(event)
        return out


def next_sequence(path):
    """Continue existing IDs, including logs with historical sequence gaps.

    Caller holds the cross-process event lock. Read only the tail rather than
    rescanning large research payloads for every generated text fragment.
    """
    try:
        source = Path(path).open('rb')
    except FileNotFoundError:
        return 0
    with source:
        source.seek(0, 2)
        position = source.tell()
        tail = b''
        while position:
            size = min(position, 8192)
            position -= size
            source.seek(position)
            tail = source.read(size) + tail
            lines = tail.split(b'\n')
            complete = lines[1:] if position else lines
            for line in reversed(complete):
                if not line.strip():
                    continue
                try:
                    event = json.loads(line)
                    if isinstance(event, dict) and isinstance(event.get('seq'), int):
                        return event['seq'] + 1
                except (ValueError, UnicodeError):
                    continue
            # The first fragment may belong to the previous complete record.
            tail = lines[0]
    return 0
