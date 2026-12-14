#!/usr/bin/env bash
# Don't hardcode the upower path: its prefix (battery_ vs mouse_) changed
# between upower versions, the kernel's hidpp_battery_N number goes up on
# every reconnect, and querying a missing path silently returns "0%".
# Several Logitech devices (keyboard, headset) can share the hidpp_battery_N
# name, so pick the one upower classifies as a mouse.
UPOWER_OUT=""
for dev in $(upower -e | grep 'hidpp_battery'); do
  out=$(upower -i "$dev")
  if grep -qx ' *mouse' <<<"$out"; then
    UPOWER_OUT=$out
    break
  fi
done
[[ -z "$UPOWER_OUT" ]] && { echo "--"; exit 0; }

STATE=$(echo "$UPOWER_OUT" | sed -n -e 's/state: \+\(.*\)/\1/p' | xargs)
PERCENTAGE=$(echo "$UPOWER_OUT" | sed -n -e 's/percentage: \+\(.*%\).*/\1/p' | xargs)

if (( $# > 1 )); then
  echo "Usage: mouse_bat.sh state|percentage"
  exit 1
fi

case "$1" in
  state)
    echo "$STATE"
    ;;
  percentage)
    echo "$PERCENTAGE"
    ;;
  *)
    echo "Usage: mouse_bat.sh state|percentage"
    exit 1
    ;;
esac
