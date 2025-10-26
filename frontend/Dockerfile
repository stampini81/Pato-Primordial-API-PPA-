## Multi-stage build: build with full Node (dev deps included), then serve static files with lightweight nginx
FROM node:20 AS build
WORKDIR /app
# copy lockfile first for reproducible installs
COPY package.json package-lock.json ./
# install all deps (dev deps required for `vite build`)
RUN npm ci --no-audit --no-fund
COPY . .
# build production assets into /app/dist
RUN npm run build

## Serve static assets with nginx for a small, stable runtime
FROM nginx:1.25-alpine
# Remove default site and copy compiled assets
RUN rm -rf /usr/share/nginx/html/*
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
# Use default nginx command
CMD ["nginx", "-g", "daemon off;"]