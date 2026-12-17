FROM node:20-alpine
WORKDIR /app
COPY src ./src
USER 1000:1000
EXPOSE 8080
CMD ["node", "src/server.js"]
