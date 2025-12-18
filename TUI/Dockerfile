FROM python:3.12-alpine
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
	PYTHONUNBUFFERED=1

COPY . .
RUN pip install --no-cache-dir textual rich requests

CMD ["python", "-m", "tui"]
