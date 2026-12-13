FROM node:24-alpine AS build
COPY --from=contratti / /src/proto/
WORKDIR /src/app-HelioS/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM nginx:stable-alpine
COPY proxy/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /src/app-HelioS/frontend/dist/soci/browser /usr/share/nginx/soci
COPY --from=build /src/app-HelioS/frontend/dist/interno/browser /usr/share/nginx/interno
