from flask_restful import Resource, request
from http import HTTPStatus
from api.utils.common_utils import verify_field_in_res, get_ignorecase_regex
import logging

logger = logging.getLogger(__name__)


class UserApi(Resource):
    def get(self, uname=None):
        from api.daos.userDAO import UserDAO
        u_dao = UserDAO()
        return u_dao.findAllResources({"name": get_ignorecase_regex(uname)})

    def post(self):
        api_key = request.headers.get("api_key")
        user = request.get_json()
        need_verified_fields = ["name", "age"]
        if not verify_field_in_res(need_verified_fields, user):
            return {"rep_code": HTTPStatus.METHOD_NOT_ALLOWED, "msg": "Please provide {} fields in payload".format(need_verified_fields)}, int(HTTPStatus.METHOD_NOT_ALLOWED)

        from api.daos.userDAO import UserDAO
        u_dao = UserDAO()

        selector = {
            "name": get_ignorecase_regex(user["name"]),
            "age": int(user["age"])
        }
        ret = u_dao.insertOneResource(user, selector)
        if type(ret) is int and ret == 0:
            return {"rep_code": HTTPStatus.METHOD_NOT_ALLOWED, "msg": "The user[{}] is duplicated".format(user)}, int(HTTPStatus.METHOD_NOT_ALLOWED)

        return {"rep_code": HTTPStatus.CREATED, "msg": "The user[{}] is created successfully".format(user)}, int(HTTPStatus.CREATED)
