import traceback

import clickhouse_sqlalchemy
import pymysql
import redis
import sys
import pymongo
import paramiko
import pandas as pd
from clickhouse_sqlalchemy import make_session, exceptions
from sqlalchemy import create_engine
from utils.recordlog import logs
from dbutils.pooled_db import PooledDB
from conf.operationConfig import OperationConfig


conf = OperationConfig()


class MysqlPool:
    def __init__(self):
        print("\n[系统启动] 正在初始化 MySQL 全局连接池...")
        self.pool = PooledDB(
            creator=pymysql,          # 使用的数据库模块
            maxconnections=10,        # 连接池允许的最大连接数
            mincached=2,              # 初始化时，连接池中至少创建的空闲的连接
            maxcached=5,              # 连接池中最多闲置的连接
            blocking=True,            # 连接池中如果没有可用连接后，是否阻塞等待
            host=conf.get_section_mysql('host'),
            port=int(conf.get_section_mysql('port')),
            user=conf.get_section_mysql('username'),
            password=conf.get_section_mysql('password'),
            database=conf.get_section_mysql('database'),
            charset='utf8',
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True
        )

    def get_conn(self):
        """从池子里拿一个连接"""
        return self.pool.connection()

    def close_pool(self):
        """销毁整个连接池"""
        self.pool.close()
        print("\n[系统关闭] MySQL 全局连接池已销毁。")


class ConnectRedis:

    def __init__(self):
        self.pool = None
        self.client = None

    def get_client(self):
        if self.pool is None:
            try:
                self.pool = redis.ConnectionPool(host=conf.get_section_redis("host"),
                                                 port=int(conf.get_section_redis("port")),
                                                 password=conf.get_section_redis("password"),
                                                 decode_responses=True)
                self.client = redis.Redis(connection_pool=self.pool)
                # PING 一下，测试是否可以连接，连不上直接抛异常，绝不吞噬！
                self.client.ping()
            except Exception as e:
                logs.error(f"Redis 连接致命失败: {str(traceback.format_exc())}")
                raise e
        return self.client



class ConnectClickHouse:
    """
    clickhouse有两个端口，8123和9000,分别用于接收 http协议和tcp协议请求，管理后台登录用的8123(jdbc连接)，
    而程序连接clickhouse(driver连接)则需要使用9000端口。如果在程序中使用8123端口连接就会报错
    """

    def __init__(self):

        config = {
            'server_host': conf.get_section_clickhouse('host'),
            'port': conf.get_section_clickhouse('port'),
            'user': conf.get_section_clickhouse('username'),
            'password': conf.get_section_clickhouse('password'),
            'db': conf.get_section_clickhouse('db'),
            'send_receive_timeout': conf.get_section_clickhouse('timeout')
        }
        try:
            connection = 'clickhouse://{user}:{password}@{server_host}:{port}/{db}'.format(**config)
            engine = create_engine(connection, pool_size=100, pool_recycle=3600, pool_timeout=20)
            self.session = make_session(engine)
            logs.info("""成功连接到clickhouse--
            server_host：{server_host}
            port：{port}
            database：{db}
            timeout：{send_receive_timeout}
            """.strip().format(**config))
        except Exception:
            logs.error(str(traceback.format_exc()))

    def sql(self, sql):
        """
        :param sql: sql语句后面不要带分号;，有时带上会报错
        :return:
        """
        cursor = self.session.execute(sql)
        try:
            fields = cursor._metadata.keys
            df = pd.DataFrame([dict(zip(fields, item)) for item in cursor.fetchall()])
            return df
        except clickhouse_sqlalchemy.exceptions.DatabaseException:
            logs.error('SQL语法错误，请检查SQL语句')
        except Exception as e:
            print(e)
        finally:
            cursor.close()
            self.session.close()


class ConnectMongo(object):

    def __init__(self):

        mg_conf = {
            'host': conf.get_section_mongodb("host"),
            'port': int(conf.get_section_mongodb("port")),
            'user': conf.get_section_mongodb("username"),
            'passwd': conf.get_section_mongodb("password"),
            'db': conf.get_section_mongodb("database")
        }

        try:
            client = pymongo.MongoClient(
                'mongodb://{user}:{passwd}@{host}:{port}/{db}'.format(**mg_conf))
            self.db = client[mg_conf['db']]
            logs.info("连接到MongoDB，ip:{host}，port:{port}，database：{db}".format(**mg_conf))
        except Exception as e:
            logs.error(e)

    def use_collection(self, collection):
        try:
            collect_table = self.db[collection]
        except Exception as e:
            logs.error(e)
        else:
            return collect_table

    def insert_one_data(self, data, collection):
        """
        :param data: 插入的数据
        :param collection: 插入集合
        :return:
        """
        try:
            self.use_collection(collection).insert_one(data)
        except Exception as e:
            logs.error(e)

    def insert_many_data(self, documents, collection):
        """
        :param args: 插入多条数据
        :param collection:
        :return:
        """
        if not isinstance(documents, list):
            raise TypeError("参数必须是一个非空的列表")
        for item in documents:
            try:
                self.use_collection(collection).insert_many([item])
            except Exception as e:
                logs.error(e)
                return None

    def query_one_data(self, query_parame, collection):
        """
        查询一条数据
        :param query_parame: 查询参数，dict类型，如：{'entId':'2192087652225949165'}
        :param collection: Mongo集合，数据存放路径，集合存储在database，集合类似mysql的表
        :return:
        """
        if not isinstance(query_parame, dict):
            raise TypeError("查询参数必须为dict类型")
        try:
            res = self.use_collection(collection=collection).find_one(query_parame)
            return res
        except Exception as e:
            logs.error(e)

    def query_all_data(self, collection, query_parame=None, limit_num=sys.maxsize):
        """
        查询多条数据
        :param collection: Mongo集合，数据存放路径，集合存储在database，集合类似mysql的表
        :param query_parame: 查询参数，dict类型，如：{'entId':'2192087652225949165'}
        :param limit_num: 查询数量限制
        :return:
        """

        table = self.use_collection(collection)
        if query_parame is not None:
            if not isinstance(query_parame, dict):
                raise TypeError("查询参数必须为dict类型")
        try:
            query_results = table.find(query_parame).limit(limit_num)  # limit限制结果集查询数量
            res_list = [res for res in query_results]
            return res_list
        except Exception:
            return None

    def update_collection(self, query_conditions, after_change, collection):
        """
        :param query_conditions: 目标参数
        :param after_change: 需要更改的数据
        """
        if not isinstance(query_conditions, dict) or not isinstance(after_change, dict):
            raise TypeError("参数必须为dict类型")
        res = self.query_one_data(query_conditions, collection)
        if res is not None:
            try:
                self.use_collection(collection).update_one(query_conditions, {"$set": after_change})
            except Exception as e:
                logs.error(e)
                return None
        else:
            logs.info("查询条件不存在")

    def delete_collection(self, search, collection):
        """删除一条数据"""
        if not isinstance(search, dict):
            raise TypeError("参数必须为dict类型")
        try:
            self.use_collection(collection).delete_one(search)
        except Exception as e:
            logs.error(e)

    def delete_many_collection(self, search, collecton):
        try:
            self.use_collection(collecton).delete_many(search)
        except Exception:
            return None

    def drop_collection(self, collection):
        """删除集合"""
        try:
            self.use_collection(collection).drop()
            logs.info("delete success")
        except Exception:
            return None


class ConnectSSH(object):
    """连接SSH终端服务"""

    def __init__(self,
                 host=None,
                 port=22,
                 username=None,
                 password=None,
                 timeout=None):
        self.__conn_info = {
            'hostname': conf.get_section_ssh('host') if host is None else host,
            'port': int(conf.get_section_ssh('port')) if port is not None else port,
            'username': conf.get_section_ssh('username') if username is None else username,
            'password': conf.get_section_ssh('password') if password is None else password,
            'timeout': int(conf.get_section_ssh('timeout')) if timeout is None else timeout
        }

        self.__client = paramiko.SSHClient()
        self.__client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self.__client.connect(**self.__conn_info)

        if self.__client:
            logs.info('{}服务端连接成功'.format(self.__conn_info['hostname']))

    def get_ssh_content(self, command=None):
        stdin, stdout, stderr = self.__client.exec_command(
            command if command is not None else conf.get_section_ssh('command'))
        content = stdout.read().decode()
        return content


class ConnectOracle:
    def __init__(self):
        pass
