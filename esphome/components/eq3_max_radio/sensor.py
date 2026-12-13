# SPDX-License-Identifier: MIT
import esphome.codegen as cg
from esphome.components import sensor
import esphome.config_validation as cv
from esphome.const import (
    DEVICE_CLASS_SIGNAL_STRENGTH,
    ENTITY_CATEGORY_DIAGNOSTIC,
    STATE_CLASS_MEASUREMENT,
    STATE_CLASS_TOTAL_INCREASING,
    UNIT_DECIBEL_MILLIWATT,
    UNIT_SECOND,
)

from . import CONF_EQ3_MAX_RADIO_ID, Eq3MaxRadio

SENSORS = {
    "airtime_last_hour": sensor.sensor_schema(
        unit_of_measurement=UNIT_SECOND, accuracy_decimals=1,
        state_class=STATE_CLASS_MEASUREMENT, entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
    ),
    "credit": sensor.sensor_schema(
        unit_of_measurement=UNIT_SECOND, accuracy_decimals=2,
        state_class=STATE_CLASS_MEASUREMENT, entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
    ),
    "received": sensor.sensor_schema(
        accuracy_decimals=0, state_class=STATE_CLASS_TOTAL_INCREASING, entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
    ),
    "sent": sensor.sensor_schema(
        accuracy_decimals=0, state_class=STATE_CLASS_TOTAL_INCREASING, entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
    ),
    "rssi": sensor.sensor_schema(
        unit_of_measurement=UNIT_DECIBEL_MILLIWATT, accuracy_decimals=1, device_class=DEVICE_CLASS_SIGNAL_STRENGTH,
        state_class=STATE_CLASS_MEASUREMENT, entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
    ),
    "chip_version": sensor.sensor_schema(accuracy_decimals=0, entity_category=ENTITY_CATEGORY_DIAGNOSTIC),
}

CONFIG_SCHEMA = cv.Schema(
    {cv.GenerateID(CONF_EQ3_MAX_RADIO_ID): cv.use_id(Eq3MaxRadio)}
    | {cv.Optional(key): schema for key, schema in SENSORS.items()}
)


async def to_code(config):
    parent = await cg.get_variable(config[CONF_EQ3_MAX_RADIO_ID])
    for key in SENSORS:
        if key in config:
            sens = await sensor.new_sensor(config[key])
            cg.add(getattr(parent, f"set_{key}_sensor")(sens))
