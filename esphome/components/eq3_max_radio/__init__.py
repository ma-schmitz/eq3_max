# SPDX-License-Identifier: MIT
"""eq3_max_radio: an ESP32 with a CC1101 as network radio module for eq3_max.

The ESP speaks the subset of the culfw text protocol eq3_max uses on a TCP port
(2323, like a flashed MAX! Cube) and acknowledges telegrams to eq3_max's virtual
devices itself ("Zv"). All device logic stays in eq3_max.
"""

import esphome.codegen as cg
from esphome import pins
from esphome.components import spi
import esphome.config_validation as cv
from esphome.const import CONF_ID, CONF_PORT

CODEOWNERS = ["@ma-schmitz"]
DEPENDENCIES = ["spi"]
MULTI_CONF = False

CONF_EQ3_MAX_RADIO_ID = "eq3_max_radio_id"
CONF_GDO0_PIN = "gdo0_pin"
CONF_FREQUENCY_OFFSET = "frequency_offset"

eq3_max_radio_ns = cg.esphome_ns.namespace("eq3_max_radio")
Eq3MaxRadio = eq3_max_radio_ns.class_("Eq3MaxRadio", cg.Component, spi.SPIDevice)

CONFIG_SCHEMA = cv.All(
    cv.Schema(
        {
            cv.GenerateID(): cv.declare_id(Eq3MaxRadio),
            cv.Required(CONF_GDO0_PIN): pins.internal_gpio_input_pin_schema,
            cv.Optional(CONF_PORT, default=2323): cv.port,
            # Hz; for modules whose crystal is off (look at the deviation in the log).
            cv.Optional(CONF_FREQUENCY_OFFSET, default=0): cv.int_range(min=-100000, max=100000),
        }
    )
    .extend(cv.COMPONENT_SCHEMA)
    .extend(spi.spi_device_schema(cs_pin_required=True)),
    cv.only_on_esp32,
)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    await spi.register_spi_device(var, config)
    pin = await cg.gpio_pin_expression(config[CONF_GDO0_PIN])
    cg.add(var.set_gdo0_pin(pin))
    cg.add(var.set_port(config[CONF_PORT]))
    cg.add(var.set_frequency_offset(config[CONF_FREQUENCY_OFFSET]))
