# Use the lightweight official Nginx web server image
FROM nginx:alpine

# Remove default Nginx static assets
RUN rm -rf /usr/share/nginx/html/*

# Copy your static website files into the Nginx web root
COPY index.html style.css script.js /usr/share/nginx/html/

# Expose port 80 inside the container
EXPOSE 80

# Start Nginx in the foreground
CMD ["nginx", "-g", "daemon off;"]
