from graphene import Field, Int, ObjectType, Schema, String, List, Mutation


class UserType(ObjectType):
    id = Int()
    name = String()
    age = Int()


class Query(ObjectType):
    user = Field(UserType, user_id=Int(required=True))
    users_by_min_age = List(UserType, min_age=Int(required=True))

    users = [
        {"id": 1, "name": "Andy Doe", "age": 33},
        {"id": 2, "name": "Andia Doe", "age": 34},
        {"id": 3, "name": "Julie Sullivan", "age": 31},
        {"id": 4, "name": "John Barber", "age": 29},
    ]

    @staticmethod
    def resolve_user(root, info, user_id):
        for user in Query.users:
            if user["id"] == user_id:
                return UserType(**user)
        return None

    @staticmethod
    def resolve_users_by_min_age(root, info, min_age):
        return [
            UserType(**user)
            for user in Query.users
            if user["age"] >= min_age
        ]


class CreateUser(Mutation):
    class Arguments:
        name = String(required=True)
        age = Int(required=True)

    user = Field(UserType)

    @staticmethod
    def mutate(root, info, name, age):
        user = {
            "id": len(Query.users) + 1,
            "name": name,
            "age": age,
        }

        Query.users.append(user)

        return CreateUser(user=UserType(**user))


class UpdateUser(Mutation):
    class Arguments:
        user_id = Int(required=True)
        name = String()
        age = Int()

    user = Field(UserType)

    @staticmethod
    def mutate(root, info, user_id, name=None, age=None):
        user = None

        for u in Query.users:
            if u["id"] == user_id:
                user = u
                break

        if not user:
            return None

        if name is not None:
            user["name"] = name

        if age is not None:
            user["age"] = age

        return UpdateUser(user=UserType(**user))


class DeleteUser(Mutation):
    class Arguments:
        user_id = Int(required=True)

    user = Field(UserType)

    @staticmethod
    def mutate(root, info, user_id):
        user = None

        for idx, u in enumerate(Query.users):
            if u["id"] == user_id:
                user = u
                del Query.users[idx]
                break

        if not user:
            return None

        return DeleteUser(user=UserType(**user))


class Mutation(ObjectType):
    create_user = CreateUser.Field()
    update_user = UpdateUser.Field()
    delete_user = DeleteUser.Field()


schema = Schema(query=Query, mutation=Mutation)


gql_query = """
{
  user(userId: 1) {
    id
    name
    age
  }
}
"""


gql_create = """
mutation {
  createUser(name: "New User", age: 27) {
    user {
      id
      name
      age
    }
  }
}
"""


gql_update = """
mutation {
  updateUser(userId: 1, name: "Updated User", age: 49) {
    user {
      id
      name
      age
    }
  }
}
"""


gql_delete = """
mutation {
  deleteUser(userId: 1) {
    user {
      id
      name
      age
    }
  }
}
"""


if __name__ == "__main__":
    result = schema.execute(gql_query)
    print(result.data)

    result = schema.execute(gql_create)
    print(result.data)

    result = schema.execute(gql_update)
    print(result.data)

    result = schema.execute(gql_delete)
    print(result.data)

    if result.errors:
        print(result.errors)