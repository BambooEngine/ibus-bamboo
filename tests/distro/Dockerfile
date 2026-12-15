# Clean Ubuntu image: only git (README step 1) plus test tooling.
# ./install.sh has to install every other package itself.
ARG UBUNTU=24.04
FROM ubuntu:${UBUNTU}
ENV DEBIAN_FRONTEND=noninteractive TZ=Etc/UTC

RUN apt-get update && apt-get install -y git

# Test tooling only: virtual X server, D-Bus session, key injection, screenshots.
RUN apt-get install -y --no-install-recommends \
      sudo xvfb dbus-x11 xdotool x11-utils procps fonts-noto-core python3-gi-cairo

RUN useradd -m -s /bin/bash tester \
    && echo 'tester ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/tester
USER tester
WORKDIR /home/tester
