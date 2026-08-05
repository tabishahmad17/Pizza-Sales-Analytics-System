#!/bin/bash

# Vercel Build Script for Django Pizza Sales
echo "Building Vercel Production Environment..."

# Install dependencies
python3 -m pip install -r requirements.txt

# Run migrations
python3 manage.py makemigrations --noinput
python3 manage.py migrate --noinput

# Seed initial pizza catalog & sample sales data
python3 manage.py seed_pizza_data

# Collect static files into staticfiles/
python3 manage.py collectstatic --noinput --clear

echo "Vercel Build Complete!"
