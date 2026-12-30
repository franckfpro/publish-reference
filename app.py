import os
import socket

from flask import Flask, jsonify

app = Flask(__name__)


def get_hostname():
    return socket.gethostname()


def get_env():
    return os.environ.get("ENV", "non definie")


# Une entree du dictionnaire = une route.
# La cle donne le chemin, la valeur est soit une fonction (evaluee a
# chaque requete), soit une valeur statique (resolue au demarrage).
ROUTES = {
    "/hostname": get_hostname,
    "/env": get_env,
    # Exemple d'ajout sans toucher au reste du code :
    "/version": "1.0.0",
}


def build_view(path, resolver):
    key = path.strip("/")
    if not key:
        raise ValueError(f"Chemin de route invalide : {path!r}")

    def view():
        value = resolver() if callable(resolver) else resolver
        return jsonify({key: value})

    # Flask exige un nom de fonction de vue unique par route.
    view.__name__ = f"view_{key.replace('/', '_')}"
    return view


# Enregistrement dynamique des routes definies dans ROUTES.
for path, resolver in ROUTES.items():
    app.add_url_rule(path, view_func=build_view(path, resolver))


@app.route("/")
def index():
    return jsonify({"routes": sorted(ROUTES)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
