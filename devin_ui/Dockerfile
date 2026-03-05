FROM node:latest

# Use an official Node.js runtime as the base image
FROM node:14

# Set the working directory in the container
WORKDIR /app

# Copy package.json and package-lock.json to the working directory
COPY frontend/package*.json ./

# Install dependencies
RUN npm install

# Copy the rest of the frontend files to the working directory
COPY frontend/ .

# Expose the port on which the frontend will run
EXPOSE 3001

# Start the frontend server
CMD ["npm", "run", "start"]

