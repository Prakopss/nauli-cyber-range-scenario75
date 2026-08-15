FROM node:20-alpine

# Set working directory
WORKDIR /app

# Copy package files and install dependencies
COPY app/package*.json ./
RUN npm install --production

# Copy application source code
COPY app/ ./

# Create telemetry log directories
RUN mkdir -p /opt/admin/logs && chmod -R 777 /opt/admin/logs

# Environment configurations
ENV NODE_ENV=production
ENV PORT=3075
ENV LOG_DIR=/opt/admin/logs

# Expose target service port
EXPOSE 3075

# Start application server
CMD ["node", "server.js"]
