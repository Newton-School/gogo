# syntax=docker/dockerfile:1

# Build the sample against this checkout, including unreleased framework changes.
# Compose supplies the repository root; Dockerfile.dockerignore limits inputs.
FROM golang:1.26.12-alpine@sha256:e48d0fb2a2d1aa6959b08cc4424ac6ec0f166af3812b6beec13b56dfc401c674 AS build
WORKDIR /src
ENV GOTOOLCHAIN=local GOFLAGS=-p=1 CGO_ENABLED=0
COPY go.mod go.sum ./
COPY gogo.go ./
COPY core ./core
COPY internal ./internal
COPY admin ./admin
COPY async ./async
COPY connectors ./connectors
COPY examples/showcase ./examples/showcase
# An image-owned workspace avoids including host overrides or integration tools.
RUN go work init . ./admin ./async ./async/redis ./connectors/postgres ./connectors/redis ./examples/showcase
WORKDIR /src/examples/showcase
RUN go mod download && go mod verify
RUN go test ./... && go vet ./... \
    && go run manage.go generate --check \
    && go run manage.go makemigrations catalog --check \
    && go run manage.go makemigrations fieldlab --check \
    && go build -trimpath -ldflags="-s -w" -o /out/manage .

# No source, Go toolchain, .env, or build-time credentials in the runtime image.
FROM alpine:3.23@sha256:fd791d74b68913cbb027c6546007b3f0d3bc45125f797758156952bc2d6daf40 AS runtime
RUN addgroup -g 10001 showcase && adduser -D -u 10001 -G showcase showcase
WORKDIR /app
COPY --from=build /out/manage /app/manage
COPY --from=build /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/ca-certificates.crt
COPY --chmod=0555 examples/showcase/docker/entrypoint.sh examples/showcase/docker/setup.sh /app/docker/
COPY examples/showcase/LICENSE /app/LICENSE
USER 10001:10001
EXPOSE 8000
ENTRYPOINT ["/app/docker/entrypoint.sh"]
CMD ["runserver"]
