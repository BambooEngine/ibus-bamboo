# Clean Ubuntu image with exactly the packages the README asks for.
ARG UBUNTU=24.04
FROM ubuntu:${UBUNTU}
ENV DEBIAN_FRONTEND=noninteractive TZ=Etc/UTC

# README, "Cài lần đầu (Ubuntu GNOME)" and "Cài lần đầu (Linux Mint Cinnamon)".
# Installed with recommends, like a plain `sudo apt install` on a desktop.
RUN apt-get update && apt-get install -y \
      ibus git golang-go gcc libx11-dev libxtst-dev libgtk-3-dev \
    && apt-get install -y \
      ibus git make golang-go gcc libx11-dev libxtst-dev libgtk-3-dev \
      python3-gi gir1.2-gtk-3.0 gir1.2-ibus-1.0 gir1.2-xapp-1.0

# Test tooling only: virtual X server, D-Bus session, key injection.
RUN apt-get install -y --no-install-recommends \
      sudo xvfb dbus-x11 xdotool x11-utils procps fonts-noto-core python3-gi-cairo \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -s /bin/bash tester \
    && echo 'tester ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/tester
USER tester
WORKDIR /home/tester
