import re
from typing import Any
import yaml

CRITICAL = {"lock", "alarm_control_panel", "cover", "garage"}

def parse_yaml(text: str) -> dict[str, Any]:
    value = yaml.safe_load(text)
    if not isinstance(value, dict):
        raise ValueError("Die Automation muss ein YAML-Objekt sein")
    return value

def entity_ids(value: Any) -> set[str]:
    found: set[str] = set()
    if isinstance(value, dict):
        for key, item in value.items():
            if key in {"entity_id", "entity_ids"}:
                found.update(re.findall(r"[a-z_]+\.[a-z0-9_]+", str(item)))
            found.update(entity_ids(item))
    elif isinstance(value, list):
        for item in value:
            found.update(entity_ids(item))
    return found

def inspect(automation: dict[str, Any], known_entities: set[str]) -> dict[str, Any]:
    ids = entity_ids(automation)
    missing = sorted(ids - known_entities)
    domains = {item.split(".", 1)[0] for item in ids}
    return {"entity_ids": sorted(ids), "missing_entities": missing, "critical_domains": sorted(domains & CRITICAL), "valid": not missing}

