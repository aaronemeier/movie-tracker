ARG NODE_VERSION=24
FROM node:$NODE_VERSION-slim

ENV NEXT_TELEMETRY_DISABLED=1 \
    # The Cypress binary is only needed for end-to-end tests
    CYPRESS_INSTALL_BINARY=0 \
    COREPACK_ENABLE_DOWNLOAD_PROMPT=0

WORKDIR /app
RUN corepack enable

COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
RUN pnpm install --frozen-lockfile

COPY --chown=node:node . .

# Inline the NEXT_PUBLIC_* values into the bundle at build time
ARG APP_VERSION="0.0.1"
ARG NEXT_PUBLIC_BACKEND_URL="http://localhost:8000"
ARG NEXT_PUBLIC_DEBUG_MODE_ENABLED="false"
ARG NEXT_PUBLIC_DEMO_USER_EMAIL=""
ARG NEXT_PUBLIC_DEMO_USER_PASSWORD=""
ENV APP_VERSION=$APP_VERSION \
    NEXT_PUBLIC_BACKEND_URL=$NEXT_PUBLIC_BACKEND_URL \
    NEXT_PUBLIC_DEBUG_MODE_ENABLED=$NEXT_PUBLIC_DEBUG_MODE_ENABLED \
    NEXT_PUBLIC_DEMO_USER_EMAIL=$NEXT_PUBLIC_DEMO_USER_EMAIL \
    NEXT_PUBLIC_DEMO_USER_PASSWORD=$NEXT_PUBLIC_DEMO_USER_PASSWORD

RUN pnpm build && chown -R node:node /app/.next

ENV NODE_ENV=production
USER node
EXPOSE 3000

CMD ["pnpm", "start"]
