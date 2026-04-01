# EventBook

EventBook is a Django web application for managing and booking events. It is developed using Python 3.14, Django 5.2.12, and implements a full DevSecOps pipeline from static code analysis to cloud deployment.

\---

### Table of Contents

* [Application Overview](#application-overview)
* [Technology Stack](#technology-stack)
* [Features](#features)
* [Local Development Setup](#local-development-setup)
* [Settings Architecture](#settings-architecture)
* [CI/CD Pipeline](#cicd-pipeline)
* [AWS Infrastructure](#aws-infrastructure)
* [Security](#security)
* [Environment Variables](#environment-variables)
* [Dependency Management](#dependency)

\---

### Application Overview

EventBook allows administrators to create and manage events, and registered users to browse and book available events. The application implements role-based access with two user roles: 'admin' and 'attendee'.



\---

### Technology Stack

|Python 3.14
|Django 5.2.12
|PostgreSQL 17 (AWS RDS)
|AWS Elastic Beanstalk
|AWS S3 (Static/Media Storage)
|GitHub Actions
|Code Quality and Security Scanning - Flake8, Bandit, pip-audit, SonarQube Cloud, Docker Scout



\---

### Features

#### User Roles

* **Admin** — can create, edit, and delete events; manage users; view all bookings
* **Attendee** — can browse events, make bookings, and cancel their own bookings

#### Application Features

* User registration and login
* Role-based access control
* Event creation with image upload (stored in S3)
* Event booking with unique booking ID
* Event detail edit (Admin)
* User management (Admin)
* Booking cancellation
* Email notification on booking confirmation, cancellation, or event update

#### Automatic Admin Role Assignment

Superusers are automatically assigned the 'admin' role via a Django signal registered in 'accounts/signals.py'.

\---

### Local Development Setup

#### Prerequisites

* Python 3.14
* PostgreSQL 17 ( also pgAdmin for User Interaction)
* VS Code IDE

#### Steps

**1. Create and activate a virtual environment:**
-cd into project directory
-create virtual environment
-activate virtual environment

**2. Install dependencies through terminal:**
-pip install -r requirements.txt
-pip install -r requirements-dev.txt

**3. Create a '.env' file in the project folder and added the following keys:**
-SECRET\_KEY=your-local-secret-key
-DATABASE\_URL=postgres://postgres:yourpassword@localhost:5432/eventbooking
-DB\_PASSWORD=your-password
-DJANGO\_SETTINGS\_MODULE=eventbooking.settings.development
-DEFAULT\_FROM\_EMAIL=noreply@eventbooking.com

**4. Create the database:**

In terminal run:
-createdb eventbooking
OR
In pgAdmin create eventbooking database under Databases

**5. Run migrations through:**
-python manage.py makemigrations
-python manage.py migrate

**6. Create a superuser:**
-python manage.py createsuperuser

**7. Run the development server:**
-python manage.py runserver

The application will be available at `http://localhost:8000`.

\---

### Settings Structure

The settings are split into five files to separate concerns across environments:

|File|Purpose|Used By|
|-|-|-|
|`base.py`|Shared settings common to all environments|All other settings files|
|`development.py`|Local development - DEBUG on, console email|`manage.py` default|
|`production.py`|AWS production - S3, RDS, Gmail SMTP|Elastic Beanstalk|
|`testing.py`|CI pipeline, uses a dummy secret key|GitHub Actions Django tests job|
|`build.py`|Docker build for Docker Scout CVE scan, uses a dummy secret key|Dockerfile|

The active settings file is controlled by the `DJANGO\_SETTINGS\_MODULE` environment variable.

\---

### CI/CD Pipeline

The pipeline is defined in `.github/workflows/cicd.yml` and consists of four sequential jobs:

code\_analysis → tests → docker\_scout → deploy

Each job only runs if the previous job passes.

#### Job 1 — Static Code Analysis

Runs on every push to `main` and `develop`, and on pull requests to `main`.

|Tool|Purpose|
|-|-|
|Flake8|PEP 8 code style and syntax checking|
|Bandit|Python-specific security vulnerability scanning (`-ll` flag — Medium and High only)|
|pip-audit|Dependency vulnerability scanning against known CVE databases|
|SonarQube Cloud|Deep static analysis — bugs, code smells, security hotspots, technical debt|

#### Job 2 — Django Tests

Runs PostgreSQL 17 and executes the Django test suite using `testing.py` settings. The `DATABASE\_URL` environment variable is set to the CICD URL, NOT to the production RDS instance.

#### Job 3 — Docker Scout CVE Scan

Builds and pushes a Docker image to Docker Hub, then scans it using Docker Scout for Critical and High severity CVEs. `ignore-base: true` is set to exclude vulnerabilities inherited from the base image that are outside of our control. A `.scout-exceptions.json` file  is used to exclude CVE, which was detected on the initial scan and has no available fix. The exception has a set expiry date for 2026-12-01.

#### Job 4 — Deploy to Elastic Beanstalk

Only runs on pushes to the `main` branch. Packages the application source code into a ZIP archive (excluding `.venv`, bytecode, development requirements, and `.in` files) and deploys it to AWS Elastic Beanstalk using `einaregilsson/beanstalk-deploy`. The version label uses the commit SHA for traceability.

#### Required GitHub Secrets

|Secret|Description|
|-|-|
|`AWS\_ACCESS\_KEY_ID`|AWS access key (refresh each Learner Lab session)|
|`AWS\_SECRET\_ACCESS\_KEY`|AWS secret key (refresh each Learner Lab session)|
|`AWS\_SESSION\_TOKEN`|AWS session token (refresh each Learner Lab session)|
|`AWS\_REGION`|AWS region (e.g. `us-east-1`)|
|`ALLOWED\_HOSTS`|Comma-separated list of allowed hosts|
|`CSRF\_TRUSTED\_ORIGINS`|Comma-separated trusted origins for CSRF|
|`DOCKER\_USERNAME`|Docker Hub username|
|`DOCKER\_PASSWORD`|Docker Hub password or access token|
|`SONAR\_TOKEN`|SonarQube Cloud authentication token|

\---

### AWS Infrastructure

|Service|Purpose|Details|
|-|-|-|
|Elastic Beanstalk|Managed application hosting|Python 3.14 platform, single instance|
|EC2|Application server|Managed by Elastic Beanstalk|
|RDS|Managed PostgreSQL database|PostgreSQL 17, `eventbooking` database|
|S3|Static and media file storage|Static files under `static/`, media under `media/`|
|Elastic IP|Static public IP address|Associated with the EB EC2 instance|

#### Elastic Beanstalk Configuration

**`.ebextensions/django.config`** configures the WSGI entry point at the platform level

**`Procfile`** defines the application process using Gunicorn

**`.platform/hooks/postdeploy/01\_migrate.sh`** runs automatically after each deployment to apply database migrations and collect static files to S3

#### Learner Lab Session Checklist

This project was developed AWS Academy Learner Lab credentials expire with each session. On each new session:

1. Copy new credentials from **AWS Details → Show AWS CLI**
2. Update GitHub Secrets: `AWS\_ACCESS\_KEY\_ID`, `AWS\_SECRET\_ACCESS\_KEY`, `AWS\_SESSION\_TOKEN`
3. Update EB Environment properties with the same three values
4. Update local AWS CLI credentials (for local access)
5. Start RDS instance if stopped (**RDS → Actions → Start**)
6. Verify EB environment health is Green

\---

### Security

#### Static Analysis Results

|Tool|Result|
|-|-|
|Flake8|No style violations|
|Bandit|No Medium or High severity issues|
|pip-audit|No known vulnerabilities|
|Docker Scout|0 Critical, 0 High (with exceptions implemented)|

#### Security Configuration
* `DEBUG = False` in production
* `SECRET\_KEY` read from environment variable and never hardcoded for development or production
* `ALLOWED\_HOSTS` and `CSRF\_TRUSTED\_ORIGINS` read from environment variables
* AWS credentials are connected Elastic Beanstalk environment configurations
* `.env` file excluded from version control via `.gitignore`
* Development requirements excluded from production deployment package
* `ignore-base: true` in Docker Scout — base image CVEs excluded as outside developer control

#### HTTPS

HTTPS configuration via AWS Certificate Manager was attempted but could not be completed due to Learner Lab constraints — the Elastic Beanstalk subdomain exceeds the 64-character ACM Common Name limit and DNS validation cannot be completed as the `elasticbeanstalk.com` domain is owned by AWS. The application is fully configured for HTTPS with `SECURE\_SSL\_REDIRECT` and other related settings present in `production.py`.

\---

### Environment Variables

#### Required in Elastic Beanstalk Environment Configuration

|Variable|Description|
|-|-|
|`DJANGO\_SETTINGS\_MODULE`|`eventbooking.settings.production`|
|`SECRET\_KEY`|Django secret key|
|`DATABASE\_URL`|PostgreSQL connection string|
|`ALLOWED\_HOSTS`|Comma-separated allowed hosts|
|`CSRF\_TRUSTED\_ORIGINS`|Comma-separated trusted origins|
|`AWS\_ACCESS\_KEY\_ID`|AWS credentials|
|`AWS\_SECRET\_ACCESS\_KEY`|AWS credentials|
|`AWS\_SESSION\_TOKEN`|AWS session token|
|`AWS\_REGION`|AWS region|
|`AWS\_STORAGE\_BUCKET\_NAME`|S3 bucket name|
|`EMAIL\_BACKEND`|Django email backend|
|`EMAIL\_HOST`|SMTP host|
|`EMAIL\_PORT`|SMTP port|
|`EMAIL\_USE\_TLS`|Use TLS for email|
|`EMAIL\_HOST\_USER`|SMTP username|
|`EMAIL\_HOST\_PASSWORD`|SMTP password|
|`DEFAULT\_FROM\_EMAIL`|Default sender email address|

\---

### Dependency Management

Dependencies are managed using `pip-tools`:
Production dependencies:
-pip-compile requirements.in

Development dependencies:
-pip-compile requirements-dev.in

Never edit `requirements.txt` or `requirements-dev.txt` manually — they are generated files.

\---