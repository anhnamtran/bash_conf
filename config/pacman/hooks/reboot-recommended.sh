#!/bin/sh
# Reboot recommendation after pacman upgrades (independent of eos-reboot-recommended).
# Run as root by zz-reboot-recommended.hook; stdin = upgraded packages that matched
# its triggers. Prints which of them are actually in use, so a reboot is worthwhile.
# alpm only loads *.hook files, so this script is ignored as a hook itself.

running_kernel_pkg() {
    # If the running kernel was just upgraded its modules dir (and pkgbase) is gone,
    # so fall back to guessing from the release string.
    pkgbase=/usr/lib/modules/$(uname -r)/pkgbase
    if [ -r "$pkgbase" ]; then
        cat "$pkgbase"
        return
    fi
    case $(uname -r) in
        *-rt-lts*)   echo linux-rt-lts ;;
        *-lts*)      echo linux-lts ;;
        *-zen*)      echo linux-zen ;;
        *-hardened*) echo linux-hardened ;;
        *-rt*)       echo linux-rt ;;
        *)           echo linux ;;
    esac
}

kernel=$(running_kernel_pkg)
vendor=$(sed -n 's/^vendor_id[[:space:]]*: //p' /proc/cpuinfo | head -n 1)
reasons=""
firmware=0

while read -r pkg; do
    case $pkg in
        linux | linux-lts | linux-zen | linux-hardened | linux-rt | linux-rt-lts)
            [ "$pkg" = "$kernel" ] || continue ;;      # an alternate kernel, not running
        nvidia-open)     [ "$kernel" = linux ] || continue ;;
        nvidia-open-lts) [ "$kernel" = linux-lts ] || continue ;;
        amd-ucode)       [ "$vendor" = AuthenticAMD ] || continue ;;
        intel-ucode)     [ "$vendor" = GenuineIntel ] || continue ;;
        linux-firmware*) firmware=$((firmware + 1)); continue ;;   # collapsed below
    esac
    reasons="$reasons $pkg"
done

[ "$firmware" -eq 1 ] && reasons="$reasons linux-firmware"
[ "$firmware" -gt 1 ] && reasons="$reasons linux-firmware($firmware pkgs)"

[ -n "$reasons" ] && printf '==> Reboot recommended because of:%s\n' "$reasons"
exit 0
