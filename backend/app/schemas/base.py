"""Schema dùng chung. JSON của API dùng camelCase, code Python dùng snake_case."""

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """Mọi schema request/response kế thừa lớp này.

    Khai báo `user_id: int` thì JSON là `userId`. Nhận được cả hai cách viết.
    Router trả về schema này sẽ được FastAPI dump theo alias (camelCase).
    """

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)
