FROM node:18-alpine

WORKDIR /app

COPY package.json .
# Install dependencies. In dev, we might strictly rely on volume mount,
# but installing here ensures image has them if volume is empty initially.
RUN npm install

COPY . .

# Expose Vite port
EXPOSE 5173

# Host flag needed for Docker
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
