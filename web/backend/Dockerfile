FROM node:24-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install --omit=dev
COPY src ./src
COPY db ./db
COPY data ./data
EXPOSE 10000
CMD ["npm", "start"]
