# Buildx bake definition chaining the pinned core base image into the golden
# image in a single BuildKit invocation. Baking both targets together wires the
# core build's result into the golden build through a `target:` build context,
# so the intermediate core image never needs to be published or re-pulled.
#
# All contexts are resolved relative to the repository root (the bake working
# directory in CI and for local runs).

variable "EZ_VERSION" {
  default = "1.6.1"
}

variable "EZYARTICLE_VERSION" {
  default = "1.5.8"
}

variable "CORE_IMAGE" {
  default = "ezyplatform-stack/core:1.6.1-1.5.8-4cd08df"
}

variable "PYTHON_BASE_IMAGE" {
  default = "python:3.14-alpine@sha256:5862d971d1f0ae26b258cefa4e893556b1d3aba81bd2ff30888704ad378bab67"
}

variable "ECLIPSE_TEMURIN_BASE_IMAGE" {
  default = "eclipse-temurin:11-jre@sha256:7db5776af2396377c8aae2aa124712da7b72a5b6b014c17d77ae37eb5276f37b"
}

variable "GOLDEN_VERSION" {
  default = "1.6.1-base.1"
}

variable "GOLDEN_IMAGE" {
  default = "ezyplatform-golden:local"
}

target "core" {
  context = ".upstream/ezyplatform-docker"
  platforms = ["linux/amd64"]
  args = {
    EZ_VERSION         = EZ_VERSION
    EZYARTICLE_VERSION = EZYARTICLE_VERSION
  }
  contexts = {
    "python:3.14-alpine"    = "docker-image://${PYTHON_BASE_IMAGE}"
    "eclipse-temurin:11-jre" = "docker-image://${ECLIPSE_TEMURIN_BASE_IMAGE}"
  }
  # The intermediate core image stays inside the build; it is never exported.
  output = ["type=cacheonly"]
}

target "golden" {
  context = "deploy/golden"
  dockerfile = "Dockerfile"
  platforms = ["linux/amd64"]
  args = {
    BASE_CORE_IMAGE  = CORE_IMAGE
    PYTHON_BASE_IMAGE = PYTHON_BASE_IMAGE
    GOLDEN_VERSION   = GOLDEN_VERSION
  }
  contexts = {
    # Redirect the golden Dockerfile's `FROM ${BASE_CORE_IMAGE}` (which is
    # CORE_IMAGE) to the freshly built `core` target instead of a registry.
    "${CORE_IMAGE}" = "target:core"
  }
  tags = [GOLDEN_IMAGE]
  # Load the final golden image into the local docker daemon for smoke tests.
  output = ["type=docker"]
}
