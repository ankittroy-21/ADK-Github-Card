FROM nginx:alpine

# Install envsubst (part of gettext)
RUN apk add --no-cache gettext

# Copy static frontend
COPY index.html /usr/share/nginx/html/index.html.template

# Default backend URL (can be overridden at runtime)
ENV BACKEND_URL=http://localhost:8080

# Use a startup script to replace the backend URL placeholder and start nginx
CMD ["/bin/sh", "-c", "envsubst '${BACKEND_URL}' < /usr/share/nginx/html/index.html.template > /usr/share/nginx/html/index.html && nginx -g 'daemon off;'"]

# Expose port 80
EXPOSE 80
