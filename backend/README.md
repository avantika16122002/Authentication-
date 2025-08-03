# Backend Setup

## Installation

```sh
pip install -r requirements.txt
```

## Run the server

```sh
python -m uvicorn app.main:app --reload
```

- The API will be available at `http://localhost:8000`.
- Interactive docs at `http://localhost:8000/docs`.

## Features
- Register user with hashed password
- Login (JWT token)
- CRUD for user and their firms (user can have multiple firms)