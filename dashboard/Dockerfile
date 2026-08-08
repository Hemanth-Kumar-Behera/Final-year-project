# 1. Use a base that has Node.js (for React)
FROM node:18-alpine

WORKDIR /app

# 2. Install dependencies first (better for speed)
COPY package*.json ./
RUN npm install

# 3. Copy the frontend code
COPY . .

# 4. Start the React development server
CMD ["npm", "start"]