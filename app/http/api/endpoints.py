from app.http.api.local_auth import register, login, logout, require_auth
from flask import Flask, json, g, request
from app.kudo.service import Service as Kudo
from app.kudo.schema import GithubRepoSchema
from flask_cors import CORS

app = Flask(__name__)

CORS(app, origins=["http://localhost:3004", "http://127.0.0.1:3004"])
app.add_url_rule("/register", "register", register, methods=["POST"])
app.add_url_rule("/login", "login", login, methods=["POST"])
app.add_url_rule("/logout", "logout", logout, methods=["POST"])

@app.route("/kudos", methods=["GET"])
@require_auth
def index():
  return json_response(Kudo(g.oidc_token_info['sub']).find_all_kudos())


@app.route("/kudos", methods=["POST"])
@require_auth
def create():
  github_repo = GithubRepoSchema().load(json.loads(request.data))

  if github_repo.errors:
    return json_response({'error': github_repo.errors}, 422)

  kudo = Kudo(g.oidc_token_info['sub']).create_kudo_for(github_repo)
  return json_response(kudo)


@app.route("/kudo/<int:repo_id>", methods=["GET"])
@require_auth
def show(repo_id):
  kudo = Kudo(g.oidc_token_info['sub']).find_kudo(repo_id)

  if kudo:
    return json_response(kudo)
  else:
    return json_response({'error': 'kudo not found'}, 404)


@app.route("/kudo/<int:repo_id>", methods=["PUT"])
@require_auth
def update(repo_id):
  github_repo = GithubRepoSchema().load(json.loads(request.data))

  if github_repo.errors:
    return json_response({'error': github_repo.errors}, 422)

  kudo_service = Kudo(g.oidc_token_info['sub'])
  if kudo_service.update_kudo_with(repo_id, github_repo):
    return json_response(github_repo.data)
  else:
    return json_response({'error': 'kudo not found'}, 404)


@app.route("/kudo/<int:repo_id>", methods=["DELETE"])
@require_auth
def delete(repo_id):
  kudo_service = Kudo(g.oidc_token_info['sub'])
  if kudo_service.delete_kudo_for(repo_id):
    return json_response({})
  else:
    return json_response({'error': 'kudo not found'}, 404)


def json_response(payload, status=200):
  return (json.dumps(payload), status, {'content-type': 'application/json'})
