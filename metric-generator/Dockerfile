FROM alpine:3.19
RUN apk add --no-cache bash curl
WORKDIR /app
COPY generator.sh .
RUN chmod +x generator.sh
CMD ["./metric-generator.sh"]
