# Use official Golang image
FROM golang:1.24.5

# Install Python, pip, FFmpeg, and venv tools
RUN apt-get update && \
    apt-get install -y python3 python3-pip python3-venv ffmpeg

# Set workdir
WORKDIR /app

# Copy app files
COPY go.mod ./
COPY main.go ./
COPY templates ./templates/
COPY files ./files/
COPY script ./script/

# Create Python virtual environment
RUN python3 -m venv /opt/venv

# Upgrade pip inside the venv
RUN /opt/venv/bin/pip install --upgrade pip

# Install Python dependencies in venv
RUN /opt/venv/bin/pip install -r script/requirements.txt

# Make sure we use the venv Python when running scripts
ENV PATH="/opt/venv/bin:$PATH"

# Init Go module (if needed) and tidy
RUN go mod init subgenerator || true
RUN go mod tidy

# Expose port
EXPOSE 8080

# Run the Gin server
CMD ["go", "run", "main.go"]
