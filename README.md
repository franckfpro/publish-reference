# publish-reference
image docker de test

```bash
podman run --rm -p 5000:5000 -e ENV=recette ghcr.io/franckfpro/publish-reference:latest

curl http://127.0.0.1:5000/hostname
curl http://127.0.0.1:5000/env
```
