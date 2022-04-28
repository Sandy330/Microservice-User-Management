import logging
from api import db, restApp
import json
from api.utils.common_utils import current_milli_time, get_ignorecase_regex

logger = logging.getLogger(__name__)

COLLECTION = 'user'


class UserDAO(object):
    def __init__(self, db_client=None):
        self.db = db_client if db_client else db

        from api.schema.schema import UserSchema
        self.user_schema = UserSchema()
        self.users_schema = UserSchema(many=True)

    def findAllUser(self, selector):
        users = self.db.find_all(COLLECTION, selector)
        return self.users_schema.dump(users)

    def findUserByUsername(self, username, **kwargs):
        projection = kwargs["projection"] if "projection" in kwargs else {}

        if username:
            sel = {"username": get_ignorecase_regex(username)}
            find_user = self.db.find_all_with_projection(
                COLLECTION, sel, projection)
            return self.users_schema.dump(find_user) or None
        return None

    def insertOneUser(self, user):
        find_user = self.findUserByUsername(user["username"])

        if not find_user:
            from api.daos.idCounterDAO import IDCounterDAO
            id_counter_dao = IDCounterDAO()

            user["id"] = id_counter_dao.getIdFromCounter(COLLECTION)
            now = current_milli_time()
            user["createdInMS"] = now
            user["updatedInMS"] = now

            user["createdBy"] = user["createdBy"] if "createdBy" in user else restApp.config['DEFAULT_CREATOR']
            user["updatedBy"] = user["updatedBy"] if "updatedBy" in user else restApp.config['DEFAULT_CREATOR']

            logger.info(
                "Insert a user with payload{}".format(json.dumps(user)))
            return self.db.create_one(COLLECTION, user).inserted_id
        else:
            return 0

    def deleteUser(self, del_filter):
        del_ret = self.db.delete_many(COLLECTION, del_filter)
        return del_ret

    def updateUser(self, selector, updator):
        self.db.update(COLLECTION, selector, updator)

    def updateUserTokenWithUserName(self, username, token):
        return self.db.update(
            COLLECTION,
            {"username": get_ignorecase_regex(username)},
            {"$set": {"cst_token": token}}
        )

    def updateUCMId(self, username, ucmid):
        return self.db.update(
            COLLECTION,
            {"username": get_ignorecase_regex(username)},
            {"$set": {"ucmid": ucmid}}
        )

    def getRolesWithUsername(self, username):
        pass
