FROM ghcr.io/home-assistant/amd64-base-python:3.12-alpine3.22
WORKDIR /app
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt
COPY backend /app/backend
COPY frontend /app/frontend
COPY run.sh /app/run.sh
RUN chmod +x /app/run.sh
EXPOSE 8099
CMD ["/app/run.sh"]

