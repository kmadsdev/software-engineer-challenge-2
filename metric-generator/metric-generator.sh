#!/bin/bash

# Endpoint for sending metrics to the Hyperf API.
# Override with ENDPOINT env var if needed.
ENDPOINT=${ENDPOINT:-"http://api:9501/metrics/ingest"}

function sendCurl() {
    curl -sS -X POST "${ENDPOINT}" \
        -H 'Content-Type: application/json' \
        -d "{\"metricName\":\"${1}\",\"appName\":\"${2}\",\"value\":${3}}"
}

while true; do
    sendCurl "response_time" "ms-system-01" ${RANDOM:0:3}
    sendCurl "error_rate_percentile" "ms-system-01" ${RANDOM:0:2}
    sendCurl "throughput" "ms-system-01" ${RANDOM:0:5}

    sendCurl "response_time" "ms-system-02" ${RANDOM:0:3}
    sendCurl "error_rate_percentile" "ms-system-02" ${RANDOM:0:2}
    sendCurl "throughput" "ms-system-02" ${RANDOM:0:5}

    sendCurl "response_time" "ms-system-03" ${RANDOM:0:3}
    sendCurl "error_rate_percentile" "ms-system-03" ${RANDOM:0:2}
    sendCurl "throughput" "ms-system-03" ${RANDOM:0:5}

    sendCurl "response_time" "ms-system-04" ${RANDOM:0:3}
    sendCurl "error_rate_percentile" "ms-system-04" ${RANDOM:0:2}
    sendCurl "throughput" "ms-system-04" ${RANDOM:0:5}

    sendCurl "response_time" "ms-system-05" ${RANDOM:0:3}
    sendCurl "error_rate_percentile" "ms-system-05" ${RANDOM:0:2}
    sendCurl "throughput" "ms-system-05" ${RANDOM:0:5}

    sleep 30
done
