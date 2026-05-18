"""Config flow for the Plant Monitor integration."""

from collections.abc import Mapping
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_NAME
from homeassistant.helpers import selector
from homeassistant.helpers.schema_config_entry_flow import (
    SchemaCommonFlowHandler,
    SchemaConfigFlowHandler,
    SchemaFlowError,
    SchemaFlowFormStep,
)

from .const import (
    ALL_SENSOR_CONF_KEYS,
    CONF_CHECK_DAYS,
    CONF_MAX_BRIGHTNESS,
    CONF_MAX_CONDUCTIVITY,
    CONF_MAX_MOISTURE,
    CONF_MAX_TEMPERATURE,
    CONF_MIN_BATTERY_LEVEL,
    CONF_MIN_BRIGHTNESS,
    CONF_MIN_CONDUCTIVITY,
    CONF_MIN_MOISTURE,
    CONF_MIN_TEMPERATURE,
    CONF_SENSOR_BATTERY_LEVEL,
    CONF_SENSOR_BRIGHTNESS,
    CONF_SENSOR_CONDUCTIVITY,
    CONF_SENSOR_MOISTURE,
    CONF_SENSOR_TEMPERATURE,
    DEFAULT_CHECK_DAYS,
    DEFAULT_MAX_CONDUCTIVITY,
    DEFAULT_MAX_MOISTURE,
    DEFAULT_MIN_BATTERY_LEVEL,
    DEFAULT_MIN_CONDUCTIVITY,
    DEFAULT_MIN_MOISTURE,
    DOMAIN,
)

_SENSOR_SELECTOR = selector.EntitySelector(
    selector.EntitySelectorConfig(domain="sensor")
)

OPTIONS_SCHEMA = vol.Schema(
    {
        vol.Optional(CONF_SENSOR_MOISTURE): _SENSOR_SELECTOR,
        vol.Optional(CONF_SENSOR_BATTERY_LEVEL): _SENSOR_SELECTOR,
        vol.Optional(CONF_SENSOR_TEMPERATURE): _SENSOR_SELECTOR,
        vol.Optional(CONF_SENSOR_CONDUCTIVITY): _SENSOR_SELECTOR,
        vol.Optional(CONF_SENSOR_BRIGHTNESS): _SENSOR_SELECTOR,
        vol.Optional(
            CONF_MIN_MOISTURE, default=DEFAULT_MIN_MOISTURE
        ): selector.NumberSelector(
            selector.NumberSelectorConfig(
                mode=selector.NumberSelectorMode.BOX, step=1, min=0, max=100
            )
        ),
        vol.Optional(
            CONF_MAX_MOISTURE, default=DEFAULT_MAX_MOISTURE
        ): selector.NumberSelector(
            selector.NumberSelectorConfig(
                mode=selector.NumberSelectorMode.BOX, step=1, min=0, max=100
            )
        ),
        vol.Optional(
            CONF_MIN_BATTERY_LEVEL, default=DEFAULT_MIN_BATTERY_LEVEL
        ): selector.NumberSelector(
            selector.NumberSelectorConfig(
                mode=selector.NumberSelectorMode.BOX, step=1, min=0, max=100
            )
        ),
        vol.Optional(CONF_MIN_TEMPERATURE): selector.NumberSelector(
            selector.NumberSelectorConfig(
                mode=selector.NumberSelectorMode.BOX, step="any"
            )
        ),
        vol.Optional(CONF_MAX_TEMPERATURE): selector.NumberSelector(
            selector.NumberSelectorConfig(
                mode=selector.NumberSelectorMode.BOX, step="any"
            )
        ),
        vol.Optional(
            CONF_MIN_CONDUCTIVITY, default=DEFAULT_MIN_CONDUCTIVITY
        ): selector.NumberSelector(
            selector.NumberSelectorConfig(
                mode=selector.NumberSelectorMode.BOX, step=1, min=0
            )
        ),
        vol.Optional(
            CONF_MAX_CONDUCTIVITY, default=DEFAULT_MAX_CONDUCTIVITY
        ): selector.NumberSelector(
            selector.NumberSelectorConfig(
                mode=selector.NumberSelectorMode.BOX, step=1, min=0
            )
        ),
        vol.Optional(CONF_MIN_BRIGHTNESS): selector.NumberSelector(
            selector.NumberSelectorConfig(
                mode=selector.NumberSelectorMode.BOX, step=1, min=0
            )
        ),
        vol.Optional(CONF_MAX_BRIGHTNESS): selector.NumberSelector(
            selector.NumberSelectorConfig(
                mode=selector.NumberSelectorMode.BOX, step=1, min=0
            )
        ),
        vol.Optional(
            CONF_CHECK_DAYS, default=DEFAULT_CHECK_DAYS
        ): selector.NumberSelector(
            selector.NumberSelectorConfig(
                mode=selector.NumberSelectorMode.BOX, step=1, min=1
            )
        ),
    }
)

CONFIG_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_NAME): selector.TextSelector(),
    }
).extend(OPTIONS_SCHEMA.schema)


async def _validate_sensors(
    handler: SchemaCommonFlowHandler, user_input: dict[str, Any]
) -> dict[str, Any]:
    """Validate that at least one sensor entity is selected."""
    if not any(user_input.get(key) for key in ALL_SENSOR_CONF_KEYS):
        raise SchemaFlowError("no_sensors_selected")
    return user_input


CONFIG_FLOW: dict[str, SchemaFlowFormStep] = {
    "user": SchemaFlowFormStep(
        schema=CONFIG_SCHEMA,
        validate_user_input=_validate_sensors,
    ),
}

OPTIONS_FLOW: dict[str, SchemaFlowFormStep] = {
    "init": SchemaFlowFormStep(
        schema=OPTIONS_SCHEMA,
        validate_user_input=_validate_sensors,
    ),
}


class ConfigFlowHandler(SchemaConfigFlowHandler, domain=DOMAIN):
    """Handle a config or options flow for Plant Monitor."""

    MINOR_VERSION = 1

    config_flow = CONFIG_FLOW
    options_flow = OPTIONS_FLOW
    options_flow_reloads = True

    def async_config_entry_title(self, options: Mapping[str, Any]) -> str:
        """Return config entry title."""
        return str(options[CONF_NAME])

    async def async_step_import(
        self, import_data: dict[str, Any]
    ) -> ConfigFlowResult:
        """Import a plant from configuration.yaml."""
        self._async_abort_entries_match({CONF_NAME: import_data[CONF_NAME]})
        return ConfigFlow.async_create_entry(
            self,
            title=import_data[CONF_NAME],
            data={},
            options=import_data,
        )
