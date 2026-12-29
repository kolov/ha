try:
    # For the linter
    from pyscript_types import state, service, log, state_trigger
except ImportError:
    # When running in HASS/Jupyter
    pass

#########
#
# Push alerts to Assen's iPhone (Home Assistant companion app).
# Push goes out through HA's push relay, so it arrives away from home too.
#
#########

PHONE = "mobile_app_assens_iphone_2026"

CO2_SENSOR = "sensor.meter_61e8_carbon_dioxide"  # living room
CO2_LIMIT_PPM = 850
CO2_HOLD_SEC = 300


def push(title, message, critical=False):
    data = {}
    if critical:
        # iOS critical alert: plays at full volume through silent mode and Focus.
        # Needs "Critical Alerts" allowed for the HA app in iOS settings.
        data = {"push": {"sound": {"name": "default", "critical": 1, "volume": 1.0}}}
    service.call("notify", PHONE, title=title, message=message, data=data)


# state_hold_false=0 makes it edge-triggered: one alert per crossing, not one
# per sensor update while CO2 stays high.
# Trigger strings are literal (as in bathroom.py); keep them in step with the constants.
@state_trigger(
    "sensor.meter_61e8_carbon_dioxide not in ('unknown', 'unavailable') and float(sensor.meter_61e8_carbon_dioxide) > 850",
    state_hold=300,
    state_hold_false=0,
)
def co2_living_room_high():
    ppm = state.get(CO2_SENSOR)
    log.info(f"CO2 living room above {CO2_LIMIT_PPM} ppm for {CO2_HOLD_SEC}s: {ppm} ppm")
    push(
        f"CO2 living room: {ppm} ppm",
        "Time to air the room: open a window or turn up the ventilation.",
    )


@state_trigger("binary_sensor.leak_detector_emma_water_leak == 'on'", state_hold_false=0)
def water_leak_detected():
    log.warning("Water leak detected by leak_detector_emma")
    push(
        "💧 Water detected!",
        "The leak detector (leak_detector_emma) reports a wet floor. Check it as soon as possible.",
        critical=True,
    )
