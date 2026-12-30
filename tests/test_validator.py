from backend.validator import inspect, parse_yaml

def test_yaml_and_entity_validation():
    automation = parse_yaml("alias: Test\ntriggers:\n  - trigger: state\n    entity_id: binary_sensor.window\nactions:\n  - action: light.turn_on\n    target:\n      entity_id: light.room\n")
    result = inspect(automation, {"binary_sensor.window", "light.room"})
    assert result["valid"] is True
    assert result["missing_entities"] == []

def test_unknown_entity_is_rejected():
    result = inspect({"actions": [{"target": {"entity_id": "cover.unknown"}}]}, {"light.room"})
    assert result["valid"] is False
    assert result["missing_entities"] == ["cover.unknown"]

