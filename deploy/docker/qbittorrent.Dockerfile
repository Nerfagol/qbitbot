# Maintain only these OS fixes over the reviewed upstream application.
FROM lscr.io/linuxserver/qbittorrent@sha256:e887804fa9de4c60f5f0fb1f3a7e4febe40a8f69fe736f70c4e8589b1f868dab
RUN apk add --upgrade --no-cache brotli-libs=1.2.1-r0 musl=1.2.6-r3 musl-utils=1.2.6-r3 curl=8.23.0-r0 libcurl=8.23.0-r0 \
    libexpat=2.11.0-r0 zlib=1.4-r0 python3=3.14.11-r0 pyc=3.14.11-r0 \
    python3-pyc=3.14.11-r0 python3-pycache-pyc0=3.14.11-r0 \
    libcrypto3=3.5.10-r0 libssl3=3.5.10-r0 \
    busybox=1.37.0-r32 busybox-binsh=1.37.0-r32 ssl_client=1.37.0-r32
