from arq.connections import ArqRedis
from starlette.requests import HTTPConnection


def get_database(request: HTTPConnection):
    return request.app.state.db


def get_redis_pool(request: HTTPConnection) -> ArqRedis:
    return request.app.state.redis
