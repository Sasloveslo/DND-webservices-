rooms = {}

def get_room(room_id: str):
    if room_id not in rooms:
        rooms[room_id] = {
            'pieces': {},
            'hp': {},
            'map_data': {},
            'music_url': None
        }
    return rooms[room_id]
