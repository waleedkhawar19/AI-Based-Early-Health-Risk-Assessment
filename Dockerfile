# Use the official Python image from Docker Hub as a base image
FROM python:3.10-slim

# Set the working directory inside the container
WORKDIR /app

# Copy the entire project directory contents into the container at /app
COPY . /app

# Install the required Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

RUN pip install google-cloud-aiplatform

# Expose port 8080 for FastAPI
EXPOSE 8080

# Command to run FastAPI app using Uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
