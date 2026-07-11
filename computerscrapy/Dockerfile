# Use an official Python runtime as a parent image
FROM python:3.12-slim

# Install dependencies
RUN apt-get update && apt-get install -y \
    libpq-dev \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install Scrapy and other necessary packages
RUN pip install --upgrade pip
RUN pip install scrapy

# Copy the current directory contents into the container at /app
COPY . /app

# Set the working directory to /app
WORKDIR /app
