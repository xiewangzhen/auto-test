import pymysql


class RoomDAO():
    def __init__(self, conn):
        self.conn = conn

    def insert_room_byname(self, studyroom_name):
        cursor = self.conn.cursor()
        sql = '''
        insert into studyroom
        (category_id,name,total_number,current_number)
        values
        (%s,%s,%s,%s)
        '''
        cursor.execute(sql, (11, studyroom_name, 0, 20))
        self.conn.commit()

    def find_room_byname(self, room_name):
        cursor = self.conn.cursor(pymysql.cursors.DictCursor)
        sql = "SELECT * FROM studyroom WHERE name = %s"
        cursor.execute(sql, (room_name,))
        result = cursor.fetchall()
        return result

    def delete_room_byname(self, room_name):
        cursor = self.conn.cursor()
        sql = "DELETE FROM studyroom WHERE name = %s"
        cursor.execute(sql, (room_name,))
        self.conn.commit()

