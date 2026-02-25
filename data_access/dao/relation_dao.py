import pymysql


class RelationDAO():
    def __init__(self, conn):
        self.conn = conn

    def add_room(self, user_id, studyroom_id):
        cursor = self.conn.cursor(pymysql.cursors.DictCursor)
        sql = '''
        insert into relation
        (studyroom_id,user_id,state) values(%s,%s,%s)
        '''
        cursor.execute(sql, (studyroom_id, user_id, 2))

    def select_relation_byuserId(self, user_id):
        cursor = self.conn.cursor(pymysql.cursors.DictCursor)
        sql = '''
        select * from relation
        where user_id = %s
        and end_time is null
        '''
        res = cursor.execute(sql, (user_id,))
        relations = cursor.fetchall()
        return relations

    def select_state_byuserId(self, user_id):
        cursor = self.conn.cursor(pymysql.cursors.DictCursor)
        sql = '''
                select state from relation
                where user_id = %s
                and end_time is null
                '''
        res = cursor.execute(sql, (user_id,))
        relations = cursor.fetchall()
        return relations[0]["state"]

    def delete_relation_study(self, user_id, studyroom_id):
        cursor = self.conn.cursor(pymysql.cursors.DictCursor)
        sql = '''
        delete from relation
        where studyroom_id = %s and user_id = %s and end_time is null
        '''
        cursor.execute(sql, (studyroom_id, user_id))

    def update_state(self, state, user_id):
        cursor = self.conn.cursor(pymysql.cursors.DictCursor)
        sql = '''
                update relation
                set state = %s
                where user_id = %s
                and end_time is null
                '''
        cursor.execute(sql, (state, user_id))



