"""Part A: generic flattening of nested JSON. No order-specific knowledge here."""


type JsonValue = dict[str, JsonValue] | list[JsonValue] | str | int | float | bool | None


def flatten_dict(
    data: dict[str, JsonValue],
    parent_key: str = "",
    sep: str = ".",
) -> dict[str, JsonValue]:
    """Flatten nested dicts and lists into one level of dotted keys.

    Rules (the tests pin these down):
      - nested dict keys are joined with `sep`:     {"a": {"b": 1}}   -> {"a.b": 1}
      - list items use their index as the key:      {"a": [10, 20]}   -> {"a.0": 10, "a.1": 20}
      - empty dict / empty list are kept as a leaf: {"a": {}}         -> {"a": {}}
      - the input must not be modified
    """
    out: dict[str, JsonValue] = {}
    for key, value in data.items():
        if parent_key:
            full_key = parent_key + sep + key
        else:
            full_key = key
        if isinstance(value, dict) and value:
              result = flatten_dict(value,full_key,sep)
              out.update(result)
        elif isinstance(value, list) and value:
            indexed = {str(i): item for i, item in enumerate(value)}
            result = flatten_dict(indexed,full_key,sep)
            out.update(result)
        else:
            out[full_key] = value
    return out
    
