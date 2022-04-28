from flask_restful import Resource, request
from http import HTTPStatus


class UserApi(Resource):
    def get(self, uname=None):

        return {"rep_code": HTTPStatus.OK, "msg": "This is just a test, hello {}".format(uname)}, int(HTTPStatus.OK)

    def post(self):
        print(request.headers)
        test_header = request.headers.get("test_header")
        payload = request.get_json()
        print(payload)
        print(test_header)

        return "OK"
