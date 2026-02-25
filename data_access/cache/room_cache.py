
class RoomCache:

    def __init__(self, client):
        self.client = client
        self.time_top_prifix = "SRM:TOP:TIME:"
        self.member_top_key = "SRM:TOP:NUMBER"

    def get_score(self, user_id, studyroom_id):
        key = self.time_top_prifix + str(studyroom_id)
        return self.client.zscore(key, user_id)

    def add_room(self, user_id, studyroom_id):
        key = self.time_top_prifix + str(studyroom_id)
        self.client.zadd(key, {user_id: 0})

    def exit_room(self, user_id, studyroom_id):
        key = self.time_top_prifix + str(studyroom_id)
        self.client.zrem(key, user_id)

    def room_number_increa(self, studyroom_id):
        key = self.member_top_key
        self.client.zincrby(key, 1, studyroom_id)

    def room_number_decrea(self, studyroom_id):
        key = self.member_top_key
        self.client.zincrby(key, -1, studyroom_id)