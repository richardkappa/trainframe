FROM ghcr.io/home-assistant/base:3.23

# The font (TeX Gyre Heros) is in trainframe/render/fonts, so no font package is necessary.
RUN apk add --no-cache \
      python3 \
      py3-numpy \
      py3-pillow \
      rsvg-convert \
      fontconfig \
      tzdata

COPY trainframe /app/trainframe
COPY art /app/art
COPY run.sh /run.sh
RUN chmod a+x /run.sh && python3 -m compileall -q /app/trainframe

ARG BUILD_VERSION=dev
ENV TRAIN_FRAME_VERSION="${BUILD_VERSION}"
LABEL \
  io.hass.version="${BUILD_VERSION}" \
  io.hass.type="app" \
  io.hass.arch="aarch64|amd64"

CMD [ "/run.sh" ]
