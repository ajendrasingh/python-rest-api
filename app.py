import os

from flask import Flask, jsonify
from flask_smorest import Api
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate, migrate

from db import db
from blocklist import BLOCKLIST
import models

from resources.item import blp as ItemBlueprint
from resources.store import blp as StoreBlueprint
from resources.tag import blp as TagBlueprint
from resources.user import blp as UserBlueprint



def create_app(db_url=None):
    app = Flask(__name__)

    app.config["PROPAGATE_EXCEPTIONS"] = True
    app.config["API_TITLE"] = "Stores REST API"
    app.config["API_VERSION"] = "v1"
    app.config["OPENAPI_VERSION"] = "3.0.3"
    app.config["OPENAPI_URL_PREFIX"] = "/"
    app.config["OPENAPI_SWAGGER_UI_PATH"]="/swagger-ui"
    app.config["OPENAPI_SWAGGER_UI_URL"] = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"
    app.config["SQLALCHEMY_DATABASE_URI"] = db_url or os.getenv("DATABASE_URL", "sqlite:///data.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)
    migrate = Migrate(app, db)

    api = Api(app)

    app.config["JWT_SECRET_KEY"] =  "323367693567545791972471275435546195452" #os.getenv("JWT_SECRET_KEY")
    jwt = JWTManager(app)

    @jwt.token_in_blocklist_loader
    def check_if_token_in_blocklist(jwt_header, jwt_payload):
        return jwt_payload["jti"] in BLOCKLIST

    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return (
            jsonify(
                {"description": "This token has been revoked", "error": "token_revoked"}
            ),
            401
        )

    @jwt.needs_fresh_token_loader
    def fresh_token_callback(jwt_header, jwt_payload):
        return (
            jsonify(
                {
                    "description": "This token is not fresh",
                    "error": "token_not_fresh",
                }
            )
        )

    @jwt.additional_claims_loader
    def add_claims_to_jwt(identity):
        #Look in the database and see whether the user is an admin, for time being below check
        if identity == 1:
            return {"is_admin": True}
        return {"is_admin": False}

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return (
            jsonify({"message": "This token has expired", "error": "token_expired"}),
            401
        )

    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return (
            jsonify(
                {"message": "Signature verification failed. Please try again.", "error": "invalid_token"}
            ),
            401
        )

    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return (
            jsonify(
                {
                    "description": "Request does not contain access token. Please try again.",
                    "error": "authorization_required"
                }
            ),
            401
        )

    #removed below code as now using flask migrate and nt using SQLAlchemy
    # with app.app_context():
    #     db.create_all()

    api.register_blueprint(ItemBlueprint)
    api.register_blueprint(StoreBlueprint)
    api.register_blueprint(TagBlueprint)
    api.register_blueprint(UserBlueprint)

    return app

# stores = [
#     {
#         "name": "My Store",
#         "items": [
#             {
#                 "name": "Chair",
#                 "price": 100.99
#             },
#             {
#                 "name": "Table",
#                 "price": 150.99
#             }
#         ]
#     }
# ]

# @app.get("/store")
# def get_store():
#     return {"stores": list(stores.values())}

# @app.post("/store")
# def create_store():
#     store_data = request.get_json()
#     store_id = uuid.uuid4().hex
#     #new_store = {"name": request_data["name"], "items": []}
#     store = {**store_data, "id": store_id}
#     # stores.append(new_store)
#     stores[store_id] = store
#     return store, 201

# @app.post("/item")
# def create_item(name):
    # item_data = request.get_json()
    # if(
    #    "price" not in item_data
    #     or "store_id" not in item_data
    #     or "name" not in item_data
    # ):
    #     abort(400,
    #           message="Bad request, Ensure 'price', 'store_id' and 'name' are included in the JSON payload.",
    #           )
    # for item in items.values():
    #     if(
    #         item_data["name"] == item["name"]
    #         and item_data["store_id"] == item["store_id"]
    #     ):
    #         abort(400, messages="Item already exists")
    # if item_data["store_id"] not in stores:
    #     abort(404, message="Store does not exist")
    #     #return {"message": "Store does not exist"}, 404
    # # for store in stores:
    # #     if store["name"] == name:
    # #         new_item = {"name": request_data["name"], "price": request_data["price"]}
    # #         store["items"].append(new_item)
    # #         return new_item, 201
    # item_id = uuid.uuid4().hex
    # item = {**item_data, "id": item_id}
    # items[item_id] = item
    # return {"item": item}, 201


# @app.get("item")
# def get_all_items():
#     return {"items": list(items.values())}

# @app.get("/store/<string:store_id>")
# def get_store(store_id):
#     try:
#         return stores[store_id]
#     except KeyError:
#         abort(404, message="Store does not exist")

# @app.get("/store/item/<string:item_id>")
# def get_item(item_id):
#     try:
#         return items[item_id], 200
#     except KeyError:
#         abort(404, message="Item does not exist")


# @app.delete("/store/item/<string:item_id>")
# def delete_item(item_id):
#     try:
#         del items[item_id]
#         return {"message": "Item deleted"}
#     except KeyError:
#         abort(404, message="Item does not exist")


# @app.put("/store/item/<string:item_id>")
# def update_item(item_id):
#     item_data = request.get_json()
#     if "price" not in item_data or "name" not in item_data:
#         abort(400, message="Bad request, Ensure 'price' and 'name' are included in the JSON payload.")
#
#     try:
#         item = items[item_id]
#         item |= item_data
#         return item
#     except KeyError:
#         abort(404, message="Item does not exist")


# @app.delete("/store/<string:store_id>")
# def delete_store(store_id):
#     try:
#         del stores[store_id]
#         return {"message": "Store deleted"}
#     except KeyError:
#         abort(404, message="Store does not exist")