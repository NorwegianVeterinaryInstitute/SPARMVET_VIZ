"""Which shipped templates have example data (D-1022: an example-data file is optional).

A template with no example-data file names no data: its tables wait for the user's own files (W5, D-0967, D-0968, D-0764), so a test that READS the data of every shipped template
leaves it out. The set of such templates is pinned here (`test_example_data_session.py` checks that it is exactly the set found on disk), so that a template cannot lose its example
data unnoticed.
"""
from pathlib import Path
from typing import Union

from utils.example_data import example_data_file_of

# cgMLST starts without example data on purpose: the demo uploads its two files from the start (Eve, 2026-12-06).
TEMPLATES_WITHOUT_EXAMPLE_DATA = frozenset({"cgmlst_hamming"})


def has_example_data(template: Union[str, Path]) -> bool:
    return example_data_file_of(template).is_file()
