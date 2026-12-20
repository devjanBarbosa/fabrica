"""Official legacy imports, verified against the signed 1.0.34 file manifest.

Their directory names predate the personal/official distinction. New imports
use unique pessoal-* folders and must never override or ship with the method.
"""
from pathlib import PurePosixPath

OFFICIAL_LEGACY_ROOTS = frozenset({
    'pessoal-02ca4244',
    'pessoal-15934ffe',
    'pessoal-16e671c2',
    'pessoal-58deff70',
    'pessoal-e3527d81',
})


def is_personal(path):
    parts = PurePosixPath(path).parts
    return (len(parts) > 1 and parts[0].casefold() == 'skills'
            and parts[1].casefold().startswith('pessoal-')
            and parts[1] not in OFFICIAL_LEGACY_ROOTS)
