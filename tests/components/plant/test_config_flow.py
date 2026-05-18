"""Tests for the Plant Monitor config flow."""

from unittest.mock import patch

from homeassistant.components.plant.const import (
    CONF_CHECK_DAYS,
    CONF_MAX_MOISTURE,
    CONF_MIN_MOISTURE,
    CONF_SENSOR_BRIGHTNESS,
    CONF_SENSOR_MOISTURE,
    CONF_SENSOR_TEMPERATURE,
    DEFAULT_CHECK_DAYS,
    DEFAULT_MAX_MOISTURE,
    DEFAULT_MIN_MOISTURE,
    DOMAIN,
)
from homeassistant.config_entries import SOURCE_IMPORT, SOURCE_USER
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.setup import async_setup_component

from tests.common import MockConfigEntry


@pytest.fixture(autouse=True)
def mock_setup_entry() -> None:
    """Mock async_setup_entry so tests don't require full HA setup."""
    with patch(
        "homeassistant.components.plant.async_setup_entry",
        return_value=True,
    ):
        yield


async def test_user_flow_creates_entry(hass: HomeAssistant) -> None:
    """Test the full user flow creates a config entry with correct options."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"

    user_input = {
        CONF_NAME: "My Cactus",
        CONF_SENSOR_MOISTURE: "sensor.plant_moisture",
        CONF_MIN_MOISTURE: 20,
        CONF_MAX_MOISTURE: 60,
        CONF_CHECK_DAYS: DEFAULT_CHECK_DAYS,
    }
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], user_input=user_input
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "My Cactus"
    assert result["options"][CONF_NAME] == "My Cactus"
    assert result["options"][CONF_SENSOR_MOISTURE] == "sensor.plant_moisture"


async def test_user_flow_no_sensor_error(hass: HomeAssistant) -> None:
    """Test that submitting no sensors raises a validation error."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        user_input={CONF_NAME: "Empty Plant"},
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "no_sensors_selected"}


async def test_user_flow_one_sensor_ok(hass: HomeAssistant) -> None:
    """Test that selecting only one sensor is sufficient."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        user_input={
            CONF_NAME: "Sparse Plant",
            CONF_SENSOR_TEMPERATURE: "sensor.plant_temp",
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["options"][CONF_SENSOR_TEMPERATURE] == "sensor.plant_temp"


async def test_duplicate_name_aborted(hass: HomeAssistant) -> None:
    """Test that creating a plant with a duplicate name is aborted."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        options={CONF_NAME: "Ficus", CONF_SENSOR_MOISTURE: "sensor.moisture"},
        title="Ficus",
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        user_input={
            CONF_NAME: "Ficus",
            CONF_SENSOR_MOISTURE: "sensor.moisture2",
        },
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_import_creates_entry(hass: HomeAssistant) -> None:
    """Test that SOURCE_IMPORT creates a config entry from flat options."""
    import_data = {
        CONF_NAME: "Imported Cactus",
        CONF_SENSOR_MOISTURE: "sensor.moisture",
        CONF_SENSOR_BRIGHTNESS: "sensor.brightness",
        CONF_MIN_MOISTURE: 25,
        CONF_MAX_MOISTURE: 55,
    }
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_IMPORT}, data=import_data
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Imported Cactus"
    assert result["options"] == import_data


async def test_import_deduplication(hass: HomeAssistant) -> None:
    """Test that importing the same plant name twice aborts the second import."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        options={CONF_NAME: "Aloe", CONF_SENSOR_MOISTURE: "sensor.moisture"},
        title="Aloe",
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_IMPORT},
        data={CONF_NAME: "Aloe", CONF_SENSOR_MOISTURE: "sensor.moisture"},
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_async_setup_fires_import(hass: HomeAssistant) -> None:
    """Test that async_setup triggers an import flow for each YAML plant."""
    yaml_config = {
        "plant": {
            "my_fern": {
                "sensors": {"moisture": "sensor.fern_moisture"},
                "min_moisture": 30,
            }
        }
    }

    with patch(
        "homeassistant.components.plant.async_setup_entry",
        return_value=True,
    ), patch.object(
        hass.config_entries.flow,
        "async_init",
        wraps=hass.config_entries.flow.async_init,
    ) as mock_init:
        await async_setup_component(hass, "plant", yaml_config)
        await hass.async_block_till_done()

    calls = [
        call
        for call in mock_init.call_args_list
        if call.args and call.args[0] == DOMAIN
    ]
    assert len(calls) == 1
    call_data = calls[0].kwargs.get("data") or calls[0].args[2]
    assert call_data[CONF_NAME] == "my_fern"
    assert call_data[CONF_SENSOR_MOISTURE] == "sensor.fern_moisture"
    assert call_data["min_moisture"] == 30


async def test_options_flow_shows_current_values(hass: HomeAssistant) -> None:
    """Test that the options flow init step is pre-filled with current values."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        options={
            CONF_NAME: "Aloe Vera",
            CONF_SENSOR_MOISTURE: "sensor.aloe_moisture",
            CONF_MIN_MOISTURE: DEFAULT_MIN_MOISTURE,
            CONF_MAX_MOISTURE: DEFAULT_MAX_MOISTURE,
        },
        title="Aloe Vera",
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "init"

    schema_keys = {str(k) for k in result["data_schema"].schema}
    assert CONF_SENSOR_MOISTURE in schema_keys


async def test_options_flow_updates_entry(hass: HomeAssistant) -> None:
    """Test completing options flow updates the config entry."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        options={
            CONF_NAME: "Monstera",
            CONF_SENSOR_MOISTURE: "sensor.old_moisture",
        },
        title="Monstera",
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        user_input={
            CONF_SENSOR_MOISTURE: "sensor.new_moisture",
            CONF_MIN_MOISTURE: 25,
            CONF_MAX_MOISTURE: 65,
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options[CONF_SENSOR_MOISTURE] == "sensor.new_moisture"
    assert entry.options[CONF_MIN_MOISTURE] == 25


async def test_options_flow_no_sensor_error(hass: HomeAssistant) -> None:
    """Test that clearing all sensors in options flow raises a validation error."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        options={
            CONF_NAME: "Cactus",
            CONF_SENSOR_MOISTURE: "sensor.cactus_moisture",
        },
        title="Cactus",
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        user_input={},
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "no_sensors_selected"}
