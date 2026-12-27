set shell := ["bash", "-euo", "pipefail", "-c"]

mod backend
mod frontend

# Show the available recipes
default:
    @just --list --list-submodules

# Install dependencies and the git hooks
[group('setup')]
install: backend::install frontend::install
    prek install

# Run everything CI runs
[group('ci')]
ci: backend::lint backend::test frontend::lint frontend::build

# Start the full stack
[group('stack')]
up:
    docker compose up --build

# Start only the services needed for local development
[group('stack')]
services:
    docker compose up postgres valkey mailhog

# Build the container images
[group('stack')]
docker-build:
    docker compose config --quiet
    docker compose build

# Stop the stack and delete the database
[group('stack')]
destroy-db:
    docker compose down
    docker volume rm -f movie-tracker_postgres
