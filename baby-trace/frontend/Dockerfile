# Frontend Dockerfile (for build)
FROM debian:latest AS build-env

# Install Flutter dependencies
RUN apt-get update && apt-get install -y \
    curl \
    git \
    unzip \
    xz-utils \
    zip \
    libglu1-mesa

# Install Flutter
RUN git clone https://github.com/flutter/flutter.git /usr/local/flutter
ENV PATH="/usr/local/flutter/bin:/usr/local/flutter/bin/cache/dart-sdk/bin:${PATH}"
RUN flutter precache

WORKDIR /app

# Copy application
COPY . .

# Get dependencies
RUN flutter pub get

# Build for Android
# RUN flutter build apk --release

# Build for iOS
# RUN flutter build ios --release
