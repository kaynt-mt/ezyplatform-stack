# Golden EzyPlatform runtime image for multi-instance Dokploy deployments.
#
# Builds a delta overlay of fixed base plugins/themes (public + private ZIPs)
# on top of the pinned core image without shipping Python into the final JRE
# image or duplicating the core layer bytes.
#
# Example local build (using the stack-pinned core image built by ./scripts/up.sh):
#   docker build -f deploy/golden/Dockerfile \
#     --build-arg BASE_CORE_IMAGE=ezyplatform-stack/core:1.6.1-1.5.8-4cd08df \
#     -t ghcr.io/<org>/ezyplatform-golden:1.6.1-base.1 \
#     deploy/golden

ARG BASE_CORE_IMAGE=ezyplatform-stack/core:1.6.1-1.5.8-4cd08df
ARG PYTHON_BASE_IMAGE=python:3.14-alpine@sha256:5862d971d1f0ae26b258cefa4e893556b1d3aba81bd2ff30888704ad378bab67
ARG GOLDEN_VERSION=1.6.1-base.1

FROM ${BASE_CORE_IMAGE} AS base

FROM ${PYTHON_BASE_IMAGE} AS bundle
WORKDIR /build
COPY --from=base /app/ezyplatform/settings/platform.properties /base/settings/platform.properties
COPY --from=base /app/ezyplatform/.runtime/ /base/.runtime/
COPY install-golden-bundle.py base-modules.tsv /build/
COPY private-modules/ /build/private-modules/
RUN mkdir -p /overlay && \
    python3 -I /build/install-golden-bundle.py \
      /base /overlay /build/base-modules.tsv /build/private-modules

FROM base
ARG GOLDEN_VERSION
LABEL org.opencontainers.image.title="EzyPlatform Golden Base" \
    org.opencontainers.image.version="${GOLDEN_VERSION}" \
    org.opencontainers.image.description="EzyPlatform core with fixed base plugin/theme bundle and Dokploy JVM heap wrapper"
COPY --from=bundle /overlay/ /app/ezyplatform/
COPY --chmod=755 entrypoint-golden.sh /app/entrypoint-golden.sh
ENTRYPOINT ["/app/entrypoint-golden.sh"]
