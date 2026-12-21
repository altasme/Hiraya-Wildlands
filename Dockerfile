# Server image for api, realtime and the one-shot migrate job (ENG-004b).
# Tag verified to exist on Docker Hub; pin by digest at first real deploy (KI-ENG-006).
FROM node:26.15.1-slim
WORKDIR /app
ENV NODE_ENV=production
COPY package.json package-lock.json ./
RUN npm ci --omit=dev
COPY server ./server
COPY data ./data
USER node
EXPOSE 3000
CMD ["node", "server/apps/api/src/main.ts"]
