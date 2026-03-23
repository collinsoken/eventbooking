# Start from an official Python 3.14 image
FROM python:3.14-slim
 
# Prevent Python from writing .pyc files
ENV PYTHONDONTWRITEBYTECODE=1

# Prevent Python from buffering stdout/stderr
ENV PYTHONUNBUFFERED=1
 
# Set the working directory inside the container
WORKDIR /app
 
# Copy requirements first (Docker caches this layer and speeds up rebuilds)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Upgrade pip to fix CVE-2026-1703
RUN pip install --upgrade pip
 
# Copy the rest of your project
COPY . .

# Tell Django which settings file to use during build
ENV DJANGO_SETTINGS_MODULE=eventbooking.settings.build

# Collect static files for production
RUN python manage.py collectstatic --noinput
 
# Tell Docker this container listens on port 8000
EXPOSE 8000
 
# Start the app with Gunicorn
CMD ["gunicorn", "eventbooking.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]
