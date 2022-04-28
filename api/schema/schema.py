from api import ma, restApp
from marshmallow import fields


class UserSchema(ma.Schema):
    class Meta:
        fields = ["_id",
                  "uid",
                  "name",
                  "age",
                  "createdInMS",
                  "updatedInMS",
                  "createdBy",
                  "updatedBy"]

    _id = fields.Str(required=True)
    uid = fields.Str(required=True)
    name = fields.Str(required=True)
    age = fields.Int(required=True, default=18)

    # Audit
    createdInMS = fields.Int(required=True)
    createdBy = fields.Str(required=True)
    updatedInMS = fields.Int(required=True)
    updatedBy = fields.Str(required=True)
