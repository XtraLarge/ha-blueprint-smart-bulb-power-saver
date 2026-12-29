# Smart bulbs behind a relay: soft switching, power saving, working wall switch

A Home Assistant automation blueprint for smart bulbs (for example Philips Hue) whose
mains power runs through a smart relay (for example Homematic IP, Shelly or Sonoff)
with a wall switch attached.

> **Status: experimental.** The logic runs in one home with a Homematic IP HmIP-BS2 and
> Philips Hue bulbs, there as separate automations. This combined blueprint has been
> tested with virtual devices, with and without a presence sensor. Feedback is welcome.

## What it does

| Situation | Result |
|---|---|
| Light switched by app, voice or automation | Bulbs switch softly, the relay stays on |
| Nobody around for 1 hour (adjustable) | The relay cuts the power of the dark bulbs |
| No presence sensor selected | Power is cut after the bulbs have been off for that time |
| Wall switch pressed while the bulbs are lit | Light off at once, bulbs are told to be off |
| Wall switch pressed while the bulbs are dark but powered | Power is restored at once, light on |
| Light switched by hand (optional) | Your presence automation is paused |

## Requirements

- Home Assistant 2024.10 or newer.
- The bulbs turn **on** when power returns. In the Hue app this is the power-on behavior.
  Without it the wall switch gives no light while Home Assistant is down.
- Every press of the wall switch **toggles** the relay. A switch with separate on and off
  buttons does not work: pressing "on" changes nothing while the relay is already on.
- No dimmer in the mains line. Smart bulbs need a plain on/off relay.

## Setup

### 1. Create a relay helper

Settings > Devices & services > Helpers > Create helper > Template > Light. Replace
`switch.my_relay` and `light.my_bulbs` with your own entities.

- **State:** `{{ is_state('switch.my_relay', 'on') and is_state('light.my_bulbs', 'on') }}`
- **Actions on turn on:**
  ```yaml
  - action: homeassistant.turn_on
    target:
      entity_id: switch.my_relay
  ```
- **Actions on turn off:**
  ```yaml
  - stop: The blueprint cuts the power later
  ```

### 2. Create a light group

Create a light group helper with two members: your bulbs and the relay helper. Turning the
group on switches the relay and the bulbs, turning it off only switches the bulbs.

Use **only this group** in dashboards, voice assistants and automations. Hide the relay and
do not expose it to voice assistants: if the relay is switched off while the bulbs are
dark, the blueprint takes that for a press of the wall switch and turns the light on.

### 3. Import the blueprint

Settings > Automations & scenes > Blueprints > Import blueprint, with this address:

```
https://github.com/XtraLarge/ha-blueprint-smart-bulb-power-saver/blob/main/blueprints/automation/smart_bulb_power_saver.yaml
```

Create one automation per relay. Only **Relay** and **Bulbs** are required. Select the bulbs
themselves here, not the group from step 2.

## Optional features

- **Presence sensors:** power is cut only when all selected sensors have been clear for the
  whole time. Simple motion sensors miss people who sit still, so use a longer time.
- **Pause after manual switching:** select a toggle helper, your presence automation and its
  sensor. The blueprint turns the helper on after manual switching and off again once the
  sensor has seen nobody for 30 minutes. If the light was switched on by hand, the sensor must
  also have seen somebody around that time or later, so a stuck sensor does not leave you in
  the dark. Use the helper as a bypass in your
  presence automation.
- **Keep power only while it is dark outside:** in daylight, power is cut right after the
  bulbs are off.

This blueprint does not switch the light on when somebody enters. Use a presence blueprint of
your choice for that and let it switch the light group.

## Good to know

- After the power has been cut, the next switch-on is hard: the bulbs start at their power-on
  brightness.
- Switching off at the wall is always hard, because it cuts the power.
- A second press is needed if the wall switch is pressed within a few seconds after the light
  was switched off softly, or if Home Assistant or the relay's radio link is down while the
  bulbs are dark but powered.
- A restart of Home Assistant starts the waiting time again. An hourly check catches up on
  missed switch-offs and on a
  pause that should have ended.

## License

[MIT](LICENSE)
