# Application Flask conteneurisée avec publication GHCR

Structure du dépôt :

```text
.
├── app.py
├── requirements.txt
├── Dockerfile
└── .github/workflows/docker-publish.yml
```

## app.py

```python
import os
import socket

from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/")
def index():
    return jsonify(
        {
            "routes": ["/hostname", "/env"],
        }
    )


@app.route("/hostname")
def hostname():
    return jsonify({"hostname": socket.gethostname()})


@app.route("/env")
def env():
    return jsonify({"ENV": os.environ.get("ENV", "non definie")})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
```

## requirements.txt

```text
flask==3.1.0
gunicorn==23.0.0
```

## Dockerfile

```dockerfile
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

# Utilisateur non root
RUN useradd --create-home appuser
USER appuser

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]
```

## .github/workflows/docker-publish.yml

```yaml
name: Build and publish Docker image

on:
  push:
    branches: [ main ]
  workflow_dispatch:

env:
  REGISTRY: ghcr.io
  IMAGE_NAME: ${{ github.repository }}

jobs:
  build-and-push:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write

    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Convert image name to lowercase
        id: image
        run: echo "name=${IMAGE_NAME,,}" >> "$GITHUB_OUTPUT"

      - name: Log in to GHCR
        uses: docker/login-action@v3
        with:
          registry: ${{ env.REGISTRY }}
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - name: Extract image metadata
        id: meta
        uses: docker/metadata-action@v5
        with:
          images: ${{ env.REGISTRY }}/${{ steps.image.outputs.name }}
          tags: |
            type=raw,value=latest,enable={{is_default_branch}}
            type=sha

      - name: Build and push
        uses: docker/build-push-action@v6
        with:
          context: .
          push: true
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
```

## Utilisation

Construction et exécution locale :

```bash
docker build -t flask-demo .
docker run --rm -p 5000:5000 -e ENV=production flask-demo
curl http://localhost:5000/hostname
curl http://localhost:5000/env
```

Publication : pousser le code sur la branche `main` du dépôt GitHub. L'action construit l'image et la publie dans le registre de conteneurs du dépôt (GHCR) :

```bash
ghcr.io/<proprietaire>/<depot>:latest
ghcr.io/<proprietaire>/<depot>:sha-<commit>
```

L'image est privée par défaut : pour la tirer depuis un autre hôte, la rendre publique dans les paramètres `Packages` du dépôt, ou s'authentifier avec un token GitHub disposant de la portée `read:packages`.