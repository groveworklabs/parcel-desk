# Conformance instructions

How a project that reads or writes Parcel Desk's messages checks itself against a pinned release. These instructions are for `v0.1.0`; #26 publishes the final ones for `v1.0.0`.

## 1. Pin a tag, and record its commit

Parcel Desk ships only as git tags. Pin a tag **and** the commit it names, because a tag can be moved and a commit cannot.

Find the commit an annotated tag names:

```bash
git ls-remote https://github.com/groveworklabs/parcel-desk.git 'refs/tags/v0.1.0^{}'
```

Record both in your repository, for example as two lines in your CI configuration, and check them whenever you fetch the copy:

```bash
git clone --quiet --depth 1 --branch v0.1.0 https://github.com/groveworklabs/parcel-desk.git .parcel-desk
test "$(git -C .parcel-desk rev-parse HEAD)" = "<the recorded commit>"
```

A git submodule fixed at that commit works as well.

## 2. Run the schema test

The schema test needs Python 3.12 or later and two packages, at these versions:

| Package | Version |
| :--- | :--- |
| pytest | 9.2.0 |
| jsonschema | 4.26.0 |

It does not need uv, and it never imports the application:

```bash
python -m pip install pytest==9.2.0 jsonschema==4.26.0
python -m pytest .parcel-desk/contract/tests
```

It applies seven checks to every message schema and example in your pinned copy, and fails if any of them breaks:

1. each schema is valid JSON Schema 2020-12 and lists no reserved `x-unknown-` value;
2. each accepted example is valid as published, and read strictly, with unknown properties refused at every level;
3. each accepted example stays valid with an unknown property added at each object level;
4. every declared field, at every depth, and every listed value appears in an accepted example;
5. every deny example is invalid;
6. every digest is `sha256:` and 64 lowercase hexadecimal characters, and every timestamp is UTC ending in `Z`, both checked by pattern;
7. `contract/cases.json` lists every example exactly once.

## 3. Feed `cases.json` to your own reader

The schema test checks Parcel Desk's own files. Whether **your** reader conforms is a separate question, and `contract/cases.json` answers it in any language. It lists every example, with its path relative to `contract/` and the outcome your reader must give it:

```json
{ "example": "messages/checker_response/v1/examples/deny/unknown-verdict.json", "outcome": "deny" }
```

For each case your reader handles:

- **`accept`:** your reader must accept the example as written. It must also accept it with an unknown property added at each object level, one level at a time: at the top, inside each nested object, and inside each object in an array. Readers ignore fields they do not know.
- **`deny`:** your reader must deny it. Every deny example sets one field that can grant permission, such as `verdict` or `decision`, to a value beginning `x-unknown-`. A reader denies any value it does not recognise in such a field, never treating it as permission.

A sketch in Python, for a reader with an `accepts(document) -> bool` function:

```python
import copy, json
from pathlib import Path

contract = Path(".parcel-desk/contract")


def objects(document, location=()):
    if isinstance(document, dict):
        yield location
        for name, value in document.items():
            yield from objects(value, (*location, name))
    elif isinstance(document, list):
        for index, item in enumerate(document):
            yield from objects(item, (*location, index))


for case in json.loads((contract / "cases.json").read_text())["cases"]:
    document = json.loads((contract / case["example"]).read_text())
    if case["outcome"] == "deny":
        assert not accepts(document), case["example"]
        continue
    assert accepts(document), case["example"]
    for location in objects(document):
        variant = copy.deepcopy(document)
        target = variant
        for step in location:
            target = target[step]
        target["x_unknown_property"] = True
        assert accepts(variant), (case["example"], location)
```

Filter the cases to the messages your project reads, by the path's `messages/<message>/` folder.

## 4. The three deliberate breaks

The brief's demo breaks three things on purpose, to show that the checks above catch each one.

1. **An unknown field is ignored.** Add an unknown property to an accepted example: every reader still accepts it. Step 3's loop does exactly this for every accepted case, and the schema test's check 3 does it for Parcel Desk's own schemas.
2. **An unknown value denies.** Change a verdict to a value no schema lists: the gateway's reader denies it. `messages/checker_response/v1/examples/deny/unknown-verdict.json` is that change, with `verdict: "x-unknown-verdict"`, and `cases.json` marks it `deny`. Briarhedge's reader, and any other that reads checker responses, must deny it.
3. **A rename without a new marker fails before any release.** On a throwaway branch of Parcel Desk, rename a field in a schema without changing its marker. For example, rename `test_summary` to `tests_summary` in `contract/messages/checker_response/v1/schema.json`, then commit and push. In a draft pull request of your own repository, point your pin at that throwaway commit instead of the tag, and run the schema test. It fails: the examples still carry `test_summary`, so they fail as published, read strictly and for coverage (checks 2, 3 and 4). Close the draft and delete the throwaway branch afterwards. The throwaway commit is never tagged, so the rename never reaches a release.

## 5. Move your pin

- Read `CHANGELOG.md` before moving. It names every message and marker each release adds or changes.
- Under one marker, a message only grows: no field is removed, renamed, retyped or made required, and no listed value is removed. An incompatible change gets a new marker, such as `checker_response/v2`. This repository's CI compares each schema with the same marker's schema at the previous tag and fails any pull request that breaks this.
- **Readers move first.** Move every reader's pin to a release that adds a field or value before any writer starts sending it.
- Released examples are never changed or removed while their marker is live. This repository's CI fails any pull request that tries.
