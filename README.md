# PyMARC Utilities

This is an AI generated file. 


PyMARC Utilities is a Python toolkit for handling MARC bibliographic and authority records. It combines record-file access, field search and replacement, Unicode normalization, linked 880-field swapping, fixed-field interpretation, and CSV export tools in a single repository.

MARC remains a foundational format for library catalogs, archives, authority files, and institutional repositories. Incorrect fields, inconsistent encoding, broken alternate-script links, or lost 001 control numbers can affect discovery and make migrations unreliable. This project helps library and data professionals automate those maintenance tasks consistently while keeping records available for human review.

## Table of Contents

- [Features](#features)
- [Requirements](#requirements)
- [Quick start](#quick-start)
- [`pymarc_utilities.py`](#pymarc_utilitiespy)
  - [`ENCODING`](#encoding)
    - [`uncombine_diacritics(record, skip_subfield_code)`](#uncombine_diacriticsrecord-skip_subfield_code)
  - [`FIND_AND_REPLACE`](#find_and_replace)
    - [`find(record, find_field)`](#findrecord-find_field)
    - [`find_and_replace(record, find_field, replace_with_field)`](#find_and_replacerecord-find_field-replace_with_field)
    - [`swap_bib_linked_fields(record)`](#swap_bib_linked_fieldsrecord)
  - [`File`](#file)
- [`export_csv.py`](#export_csvpy)
  - [`EXPORT_CSV`](#export_csv)
    - [`csv_filename`](#csv_filename)
    - [`is_file_found(value)`](#is_file_foundvalue)
    - [`normalized_fields_to_csv(records_list, tags_list)`](#normalized_fields_to_csvrecords_list-tags_list)
    - [`subfields_to_csv(records_list, tags_subfields_list)`](#subfields_to_csvrecords_list-tags_subfields_list)
    - [`duplicate_values_to_csv(records_or_filename, fields_to_check)`](#duplicate_values_to_csvrecords_or_filename-fields_to_check)
    - [`db_normalized_to_csv(records_list)`](#db_normalized_to_csvrecords_list)
    - [`normalized_fieldStructure_to_csv(records_list, tags_list)`](#normalized_fieldstructure_to_csvrecords_list-tags_list)
    - [`normalized_recordStructure_to_csv(records_list, tags_subfields_list)`](#normalized_recordstructure_to_csvrecords_list-tags_subfields_list)
- [Fixed 008 control-field helpers](#fixed-008-control-field-helpers)
- [Control 001 modules](#control-001-modules)
- [Jupyter notebooks](#jupyter-notebooks)
  - [`test_csv_new.ipynb`](#test_csv_newipynb)
  - [`capstone_project.ipynb`](#capstone_projectipynb)
- [Example scripts](#example-scripts)
- [Usage notes](#usage-notes)
- [Contributing](#contributing)
- [License](#license)

## Features

- Read and count binary `.mrc` files
- Retrieve records by 1-based position or range
- Find and replace tags, indicators, subfields, control fields, and regex values
- Swap linked vernacular and Romanized bibliographic fields
- Normalize composed Unicode diacritics
- Interpret MARC fixed 008 fields
- Export records and field structures to CSV
- Detect duplicate values across selected fields
- Provide interactive example scripts and Jupyter notebooks

## Requirements

- Python 3
- [PyMARC](https://pypi.org/project/pymarc/)

```bash
python3 -m venv myenv
source myenv/bin/activate
python -m pip install pymarc
```

Run repository scripts from the project root so local modules resolve correctly.

## Quick start

```python
import pymarc_utilities

marc_file = pymarc_utilities.File("bibfiles/bib_small.mrc")
print("Record count:", marc_file.get_records_count())

first_ten = marc_file.get_records(1, 10)
print("Retrieved:", len(first_ten), "records")
```

## `pymarc_utilities.py`

### `ENCODING`

The `ENCODING` class provides Unicode normalization for a PyMARC record.

#### `uncombine_diacritics(record, skip_subfield_code)`

Creates a rebuilt copy of the record and applies Unicode NFD normalization to subfield values. Composed characters such as `ā` become `a` plus combining macron `a\u0304`.

- Control fields with tags below `99` are copied unchanged.
- Variable fields retain their tags and indicators.
- Pass a subfield code to protect matching subfields.
- Pass `"?"` to normalize every subfield.

```python
encoding = pymarc_utilities.ENCODING()
normalized = encoding.uncombine_diacritics(record, "?")
```

Use this before exports or comparisons if a dataset mixes composed and decomposed diacritics.

### `FIND_AND_REPLACE`

The `FIND_AND_REPLACE` class searches and modifies records using PyMARC `Field` and `Subfield` objects. Its searches can use Python regular expressions.

#### `find(record, find_field)`

Returns a match result for a control field or variable field. A search can specify:

- Tag
- First and second indicators
- Subfield code
- Regex value
- `"?"` where an indicator should be ignored

```python
from pymarc import Field, Subfield

search_field = Field(
    tag="100",
    indicators=["1", "?"],
    subfields=[Subfield(code="a", value="^James")],
)

found = pymarc_utilities.FIND_AND_REPLACE.find(record, search_field)
```

#### `find_and_replace(record, find_field, replace_with_field)`

Applies a targeted replacement after a match is found. It can replace subfield values, subfield codes, indicators, or field tags, and returns the modified record.

```python
find_field = Field(
    tag="100",
    indicators=["1", "?"],
    subfields=[Subfield(code="a", value="James")],
)
replace_field = Field(
    tag="100",
    indicators=["1", "?"],
    subfields=[Subfield(code="a", value="Jim")],
)

modified = pymarc_utilities.FIND_AND_REPLACE.find_and_replace(
    record,
    find_field,
    replace_field,
)
```

#### `swap_bib_linked_fields(record)`

Makes the vernacular 880 value the primary field and converts the original bibliographic field into a linked 880 field.

```text
Before:
=100  1$6880-01$aRomanized name.
=880  1$6100-01/(3/r$aAlternate-script name.

After:
=100  1$6880-01$aAlternate-script name.
=880  1$6100-01$aRomanized name.
```

The method rebuilds fields in order and relies on valid subfield 6 linkage values.

### `File`

The `File` class validates a MARC file path and provides record retrieval in bounded ranges.

Properties:

- `marc_filename` gets or sets the validated path.
- `records_count` gets or sets the cached record count.

Methods:

- `get_records_count()` reads the file and returns the total record count.
- `is_file_found(value)` verifies a path or raises `ValueError`.
- `get_records(start, end)` returns an inclusive 1-based range.
- `get_records_start_count(start, rec_count)` returns up to `rec_count` records starting at 1-based `start`.

```python
marc_file = pymarc_utilities.File("bib_small.mrc")
print(marc_file.get_records_count())
records = marc_file.get_records(5000, 5009)  # Records 5000 through 5009
subset = marc_file.get_records_start_count(501, 100)
```

## `export_csv.py`

### `EXPORT_CSV`

The `EXPORT_CSV` class writes PyMARC records to CSV. Construct it with the output path, then call an export method.

```python
import export_csv

records = marc_file.get_records(1, 100)
csv_export = export_csv.EXPORT_CSV("export.csv")
```

#### `csv_filename`

A property that gets or sets the configured destination filename.

#### `is_file_found(value)`

Returns `True` when a path exists and `False` otherwise.

#### `normalized_fields_to_csv(records_list, tags_list)`

Writes selected tags as CSV columns. Each field value is formatted by PyMARC's `format_field()`, which removes subfield delimiters and codes.

```python
csv_export.normalized_fields_to_csv(records, ["100", "245", "650"])
```

#### `subfields_to_csv(records_list, tags_subfields_list)`

Writes selected subfield values as columns named by tag and subfield code, such as `245a` or `300a`.

```python
csv_export.subfields_to_csv(
    records,
    [["245", "a", "b"], ["300", "a"], ["264", "a", "c"]],
)
```

#### `duplicate_values_to_csv(records_or_filename, fields_to_check)`

Finds values that occur more than once and writes duplicate record 001 control numbers with tag, subfield, and value information.

It accepts:

- A list of PyMARC records
- A MARC filename
- Control tags such as `"001"`
- Tag/subfield mappings such as `{"020": ["a", "z"]}`
- Lists combining both formats

Every record being checked must contain a valid 001 control field.

#### `db_normalized_to_csv(records_list)`

Writes a row-oriented normalized representation of each record. It includes:

- A generated primary key
- 001 control number
- Tag sequence
- Tag
- Indicators
- Subfield sequence
- Subfield code
- Field value

The record leader is included as an `LDR` row.

#### `normalized_fieldStructure_to_csv(records_list, tags_list)`

Counts occurrences of each selected field tag per record. The output includes 001 and one count column per requested tag.

```python
csv_export.normalized_fieldStructure_to_csv(records, ["100", "245", "650"])
```

Note that this method prepends `"001"` to the supplied tag list.

#### `normalized_recordStructure_to_csv(records_list, tags_subfields_list)`

Writes one row for each selected subfield occurrence. It includes 001, tag, subfield code, and repetition number.

```python
csv_export.normalized_recordStructure_to_csv(
    records,
    ["001", {"020": ["a", "z"]}, {"245": ["a", "b"]}],
)
```

## Fixed 008 control-field helpers

The repository includes two fixed-field wrapper modules:

- [`control_bib008.py`](control_bib008.py) provides `Field008` for bibliographic 008 fields.
- [`control_auth008.py`](control_auth008.py) provides `Field008` for authority 008 fields.

```python
import control_bib008

field_008 = control_bib008.Field008(record["008"].data)
print(field_008.language)
```

## Control 001 modules

This repository currently does **not** contain `control_auth001.py` or `control_bib001.py`. Those filenames are therefore not part of the current public API.

Where the project uses control field 001:

- PyMARC exposes it through `record["001"].data`.
- `FIND_AND_REPLACE.find()` can search control fields.
- `EXPORT_CSV` uses 001 as the record identifier for duplicate and normalized exports.
- CSV exports raise `ValueError` when a record checked for 001 is missing it.

Example:

```python
control_number_field = record["001"]
if control_number_field is not None:
    control_number = control_number_field.data
```

If `control_auth001.py` or `control_bib001.py` is added later, it should have separate, focused documentation here describing its class names, properties, setters, and authority/bibliographic validation rules.

## Jupyter notebooks

### [`test_csv_new.ipynb`](test_csv_new.ipynb)

The interactive CSV notebook converted from `test_csv_new.py`. It:

1. Loads a MARC file.
2. Counts and extracts a selected record range.
3. Displays CSV export choices.
4. Accepts tag and subfield specifications.
5. Writes the selected export to a CSV file.

Use this notebook for CSV-format exploration, data validation, and demonstrating export behavior without running an entire script.

### [`capstone_project.ipynb`](capstone_project.ipynb)

The interactive notebook version of [`capstone_project.py`](capstone_project.py). It:

1. Loads a MARC file.
2. Counts all records.
3. Filters records by a language code in fixed 008 position 35-37.
4. Keeps only records containing linked 880 fields.
5. Lets the user select a 1-based subset.
6. Swaps the linked fields.
7. Writes modified records to a new `.mrc` file.

Run the cells sequentially. The default input is `bibfiles/bib_small.mrc`, and the default output is `bibfiles/tag880_swapped.mrc`.

## Example scripts

- [`test_find_replace.py`](test_find_replace.py) — field search and replacement examples
- [`test_uncombine.py`](test_uncombine.py) — Unicode normalization examples
- [`test_files.py`](test_files.py) — file counting and record retrieval examples
- [`test_008.py`](test_008.py) — fixed 008 field examples
- [`test_csv.py`](test_csv.py) and [`test_csv_new.py`](test_csv_new.py) — CSV export examples
- [`capstone_project.py`](capstone_project.py) — language filtering and 880 linked-field swap example

## Usage notes

- Record ranges use 1-based numbering.
- Regular-expression searches use Python's `re` module.
- Linked-field operations depend on subfield 6 linkage values.
- Duplicate and normalized exports generally require field 001.
- Unicode normalization changes character representation; test a small sample before bulk processing.
- Processing very large MARC files should use bounded ranges or streaming APIs.

## Contributing

Contributions are welcome. Good pull requests should:

1. Include or update a focused test or example.
2. Preserve existing public method names and range behavior.
3. Validate MARC fixtures and edge cases.
4. Use clear names and concise docstrings.
5. Keep documentation consistent with the implemented API.

## License

See the repository for the project license and third-party dependency terms.
