ZODIAC_SIGNS = {
    "白羊座": {"icon": "♈", "date_range": "3月21日-4月19日", "element": "火"},
    "金牛座": {"icon": "♉", "date_range": "4月20日-5月20日", "element": "土"},
    "双子座": {"icon": "♊", "date_range": "5月21日-6月21日", "element": "风"},
    "巨蟹座": {"icon": "♋", "date_range": "6月22日-7月22日", "element": "水"},
    "狮子座": {"icon": "♌", "date_range": "7月23日-8月22日", "element": "火"},
    "处女座": {"icon": "♍", "date_range": "8月23日-9月22日", "element": "土"},
    "天秤座": {"icon": "♎", "date_range": "9月23日-10月23日", "element": "风"},
    "天蝎座": {"icon": "♏", "date_range": "10月24日-11月22日", "element": "水"},
    "射手座": {"icon": "♐", "date_range": "11月23日-12月21日", "element": "火"},
    "摩羯座": {"icon": "♑", "date_range": "12月22日-1月19日", "element": "土"},
    "水瓶座": {"icon": "♒", "date_range": "1月20日-2月18日", "element": "风"},
    "双鱼座": {"icon": "♓", "date_range": "2月19日-3月20日", "element": "水"}
}

ZODIAC_ANIMALS = {
    "鼠": {"fortune_today": "今日运势平稳，宜稳中求进。", "element": "水"},
    "牛": {"fortune_today": "今日踏实努力，必有收获。", "element": "土"},
    "虎": {"fortune_today": "今日充满活力，宜主动出击。", "element": "木"},
    "兔": {"fortune_today": "今日运势温和，宜与人和善。", "element": "木"},
    "龙": {"fortune_today": "今日运势旺盛，贵人相助。", "element": "土"},
    "蛇": {"fortune_today": "今日智慧满满，宜深思熟虑。", "element": "火"},
    "马": {"fortune_today": "今日精力充沛，宜勇往直前。", "element": "火"},
    "羊": {"fortune_today": "今日心情愉悦，宜享受生活。", "element": "土"},
    "猴": {"fortune_today": "今日头脑灵活，宜随机应变。", "element": "金"},
    "鸡": {"fortune_today": "今日运势普通，宜守不宜进。", "element": "金"},
    "狗": {"fortune_today": "今日运势起伏，宜保持冷静。", "element": "土"},
    "猪": {"fortune_today": "今日运势不错，宜顺其自然。", "element": "水"}
}


def get_zodiac_animal(year):
    animals = ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"]
    return animals[(year - 4) % 12]
