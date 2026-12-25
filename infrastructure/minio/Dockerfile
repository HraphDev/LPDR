# MinIO Community is built from its archived source at a pinned revision.
FROM golang:1.25.6-alpine AS build

ARG MINIO_VERSION=v0.0.0-20260212201848-7aac2a2c5b7c
ENV GOBIN=/out

RUN go install github.com/minio/minio@${MINIO_VERSION}

FROM alpine:3.22

RUN addgroup -S minio \
    && adduser -S -G minio minio \
    && mkdir -p /data /home/minio \
    && chown -R minio:minio /data /home/minio

COPY --from=build /out/minio /usr/local/bin/minio

USER minio
ENTRYPOINT ["/usr/local/bin/minio"]
