# autogatesupply.net: pagina + cuentas de contratista (web, 10-dic-2026). Antes era Caddy estatico.
# Necesita un VOLUMEN montado en /data (ahi viven las cuentas: contratistas.json).
FROM node:22-alpine
WORKDIR /app
COPY index.html server.mjs ./
COPY assets ./assets
ENV PORT=80 DATA_DIR=/data NODE_ENV=production
EXPOSE 80
CMD ["node", "server.mjs"]
