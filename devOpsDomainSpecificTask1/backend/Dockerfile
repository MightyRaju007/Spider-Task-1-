#Stage 1 -> Build

FROM golang:1.26 AS builder
WORKDIR /app
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -o /app/server ./cmd/server

#STAGE 2 -> RUN 
FROM alpine:latest
RUN apk add --no-cache postgresql-client
WORKDIR /app
COPY --from=builder /app/server .
COPY wait.sh .
RUN chmod +x wait.sh
EXPOSE 8080
CMD ["sh", "wait.sh"]
