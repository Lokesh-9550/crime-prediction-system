# --- Stage 1: build the static assets with Vite ---
FROM node:22-alpine AS build

WORKDIR /app

# Install dependencies first for better layer caching. package-lock.json is
# optional (the glob simply matches nothing if it is absent).
COPY package.json package-lock.json* ./
RUN npm install

COPY . .
RUN npm run build

# --- Stage 2: serve the built SPA with nginx ---
FROM nginx:1.27-alpine

# Custom config: SPA history fallback + reverse-proxy /api to the backend.
COPY nginx.conf /etc/nginx/conf.d/default.conf

# The compiled assets.
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
