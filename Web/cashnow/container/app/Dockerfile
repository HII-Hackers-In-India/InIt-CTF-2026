FROM node:24-bookworm-slim

RUN apt-get update && apt-get upgrade -y && \
    apt-get install -y --no-install-recommends \
      build-essential libpng-dev zlib1g-dev pkg-config curl xz-utils ca-certificates && \
    rm -rf /var/lib/apt/lists/*

RUN cd /tmp && \
    curl -sSLO https://download.imagemagick.org/archive/releases/ImageMagick-7.1.0-48.tar.xz && \
    tar xf ImageMagick-7.1.0-48.tar.xz && \
    cd ImageMagick-7.1.0-48 && \
    ./configure --without-magick-plus-plus --disable-openmp -q && \
    make -j"$(nproc)" && make install && ldconfig && \
    rm -rf /tmp/ImageMagick-7.1.0-48 /tmp/ImageMagick-7.1.0-48.tar.xz

WORKDIR /app
ENV NODE_ENV=production
COPY package.json ./
RUN npm install --omit=dev
COPY server.js archive-service.js start.sh ./
COPY routes ./routes
COPY helpers ./helpers
COPY utils ./utils
COPY public ./public
COPY start.sh /start.sh
RUN chmod +x /start.sh

RUN mkdir -p /data/internal /data/private && \
    printf 'VERIFICATION STATUS: APPROVED\nCASE-HI-2026-0917\nflag: InIt{ADeyjCMSdWeDtIex1aQMQ7ZxwN6z5iVs}\n' \
      > /data/internal/verification_status.txt && \
    chmod 644 /data/internal/verification_status.txt

EXPOSE 3000
CMD ["/start.sh"]
