# FROM node:16

# WORKDIR /app

# # Install deps
# COPY package.json package-lock.json ./
# RUN npm install

# # Copy source
# COPY . .

# # Expose React dev-server port
# EXPOSE 3000

# # Start React
# CMD ["npm", "start"]

FROM node:16
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm install
COPY . .
EXPOSE 3000
CMD ["npm", "start"]
