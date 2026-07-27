# Use official Node.js 20 Alpine base image
FROM node:20-alpine AS builder

# Set working directory
WORKDIR /app

# Copy package management files
COPY package.json package-lock.json ./

# Install npm dependencies
RUN npm ci || npm install

# Copy application source files
COPY . .

# Build production bundle
RUN npm run build

# Stage 2: Serve using Node static server on port 3000
FROM node:20-alpine

WORKDIR /app

# Copy built dist files and package definition
COPY --from=builder /app/dist ./dist
COPY --from=builder /app/package.json ./package.json

# Install serve package globally to serve static dist
RUN npm install -g serve

# Expose frontend port 3000
EXPOSE 3000

# Serve static web app on port 3000
CMD ["serve", "-s", "dist", "-l", "3000"]
