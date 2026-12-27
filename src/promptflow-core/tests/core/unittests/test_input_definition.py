# ---------------------------------------------------------
# Copyright (c) Microsoft Corporation. All rights reserved.
# ---------------------------------------------------------

import pytest

from promptflow.contracts.flow import FlowInputDefinition
from promptflow.contracts.tool import InputDefinition, ValueType
from promptflow.core._serving.swagger import generate_input_field_schema


@pytest.mark.unittest
class TestFalsyInputDefaults:
    @pytest.mark.parametrize(
        "value_type,default,serialized",
        [
            (ValueType.INT, 0, "0"),
            (ValueType.DOUBLE, 0.0, "0.0"),
            (ValueType.BOOL, False, "False"),
            (ValueType.STRING, "", ""),
        ],
    )
    def test_flow_input_default_round_trip(self, value_type, default, serialized):
        definition = FlowInputDefinition.deserialize({"type": value_type.value, "default": default})
        assert definition.serialize()["default"] == serialized
        # A serialized default must survive a second round trip instead of
        # turning the input into a required one.
        restored = FlowInputDefinition.deserialize(definition.serialize())
        assert restored.default == serialized

    @pytest.mark.parametrize(
        "value_type,default,serialized",
        [
            (ValueType.INT, 0, "0"),
            (ValueType.DOUBLE, 0.0, "0.0"),
            (ValueType.BOOL, False, "False"),
        ],
    )
    def test_tool_input_default_serialized(self, value_type, default, serialized):
        definition = InputDefinition(type=[value_type], default=default)
        assert definition.serialize()["default"] == serialized

    @pytest.mark.parametrize(
        "value_type,default",
        [
            (ValueType.INT, 0),
            (ValueType.DOUBLE, 0.0),
            (ValueType.BOOL, False),
        ],
    )
    def test_swagger_schema_keeps_falsy_default(self, value_type, default):
        definition = FlowInputDefinition(type=value_type, default=default)
        schema = generate_input_field_schema(definition)
        assert "default" in schema
        assert schema["default"] == default
        assert type(schema["default"]) is type(default)

    def test_missing_default_stays_missing(self):
        flow_definition = FlowInputDefinition.deserialize({"type": "int"})
        assert "default" not in flow_definition.serialize()
        assert "default" not in generate_input_field_schema(flow_definition)
        assert "default" not in InputDefinition(type=[ValueType.INT]).serialize()
