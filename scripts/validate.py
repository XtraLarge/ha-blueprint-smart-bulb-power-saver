"""Check that every blueprint parses and that inputs and !input references match."""
import pathlib
import sys

import yaml


class Loader(yaml.SafeLoader):
    pass


used = set()


def input_tag(loader, node):
    used.add(node.value)
    return f"!input {node.value}"


Loader.add_constructor("!input", input_tag)


def defined(inputs):
    for key, value in (inputs or {}).items():
        if isinstance(value, dict) and "input" in value:
            yield from defined(value["input"])
        else:
            yield key


failed = False
files = sorted(pathlib.Path("blueprints").rglob("*.yaml"))
for path in files:
    used.clear()
    data = yaml.load(path.read_text(encoding="utf-8"), Loader)
    names = set(defined(data["blueprint"]["input"]))
    if names != used:
        failed = True
        print(f"{path}: undefined {used - names}, unused {names - used}")
    else:
        print(f"{path}: OK, {len(names)} inputs")
if not files:
    print("no blueprints found")
sys.exit(failed or not files)
