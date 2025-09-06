
import json
import sys

def json_type(value, indent=0):
    """
    Recursively infer TypeScript types from a JSON value.
    """
    if isinstance(value, dict):
        fields = []
        for k, v in value.items():
            fields.append(f'{" " * (indent+2)}{k}: {json_type(v, indent+2)};')
        return "{\n" + "\n".join(fields) + f'\n{" " * indent}' + "}"
    elif isinstance(value, list):
        if not value:
            return "any[]"
        # infer type from first element
        inner = json_type(value[0], indent+2)
        return f"{inner}[]"
    elif isinstance(value, str):
        return "string"
    elif isinstance(value, bool):
        return "boolean"
    elif isinstance(value, int):
        return "number"
    elif isinstance(value, float):
        return "number"
    elif value is None:
        return "null"
    else:
        return "any"

def generate_ts(json_file, type_name="RootObject"):
    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    ts_type = f"type {type_name} = {json_type(data)}"
    return ts_type


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python json2ts.py input.json [TypeName]")
        sys.exit(1)

    json_file = sys.argv[1]
    type_name = sys.argv[2] if len(sys.argv) > 2 else "RootObject"

    ts_output = generate_ts(json_file, type_name)
    print(ts_output)
