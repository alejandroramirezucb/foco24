FROM node:22.17-alpine AS panel
WORKDIR /panel
COPY panel/package.json panel/package-lock.json ./
RUN npm ci
COPY panel/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 FOCO24_BASE_DE_DATOS=/registro/foco24.db
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY dominio/ dominio/
COPY modelo/ modelo/
COPY servicio/ servicio/
COPY proveedor/ proveedor/
COPY datos/zonas.json datos/zonas.json
COPY modelos/ modelos/
COPY iniciar.sh ./
COPY --from=panel /panel/dist panel/dist
RUN mkdir /registro
EXPOSE 8000
CMD ["sh", "iniciar.sh"]
