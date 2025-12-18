FROM alpine:3.19
RUN apk add --no-cache bash curl
WORKDIR /app
COPY metric-generator.sh ./metric-generator.sh
RUN chmod +x ./metric-generator.sh
CMD ["./metric-generator.sh"]
