FROM nginxinc/nginx-unprivileged:1.27-alpine

USER root
# Install curl for healthcheck and remove default config
RUN apk add --no-cache curl && \
    rm /etc/nginx/conf.d/default.conf
USER nginx

# Copy custom configuration
COPY nginx.conf /etc/nginx/conf.d

# Healthcheck
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8080/ || exit 1
