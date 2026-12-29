# SmartLogi Delivery Management System

FastAPI application for managing deliveries.

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Configuration

Copy `.env.example` to `.env`, then adjust the environment variables.

## Start

```bash
uvicorn app.main:app --reload
```

The API documentation is available at `http://127.0.0.1:8000/docs`.

## Provision the initial manager

Set `DATABASE_URL` to the intended database, then run:

```bash
python -m app.modules.users.cli
```

The command prompts for the email and password without echoing the password. It
refuses to create an initial manager if one already exists. Create subsequent
accounts through the MANAGER-protected `/auth/users` endpoint.
