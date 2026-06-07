from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
import os
import json
import random
import hashlib
from datetime import datetime
from data.tarot_cards import TAROT_CARDS
from data.fortunes import FORTUNES
from data.dreams import DREAMS
from data.zodiac import ZODIAC_SIGNS, ZODIAC_ANIMALS, get_zodiac_animal

app = Flask(__name__)
CORS(app)

DB_PATH = os.path.join(os.path.dirname(__file__), 'fortune.db')


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type TEXT NOT NULL,
        data TEXT NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS daily_cache (
        date TEXT PRIMARY KEY,
        user_id TEXT DEFAULT 'default',
        data TEXT NOT NULL
    )''')
    
    conn.commit()
    conn.close()


def seed_from_date(seed_str):
    return int(hashlib.md5(seed_str.encode()).hexdigest(), 16)


def get_stars(level):
    stars = ['★', '★', '★', '★', '★']
    for i in range(5 - level):
        stars[4 - i] = '☆'
    return ''.join(stars)


def random_from_seed(seed, items):
    rng = random.Random(seed)
    return rng.choice(items)


def shuffle_from_seed(seed, items):
    rng = random.Random(seed)
    shuffled = items.copy()
    rng.shuffle(shuffled)
    return shuffled


@app.route('/api/daily-fortune', methods=['POST'])
def daily_fortune():
    data = request.json
    zodiac = data.get('zodiac', '白羊座')
    user_id = data.get('user_id', 'default')
    today = datetime.now().strftime('%Y-%m-%d')
    seed_str = f"{today}_{user_id}_{zodiac}"
    seed = seed_from_date(seed_str)
    
    rng = random.Random(seed)
    
    overall = rng.randint(3, 5)
    love = rng.randint(2, 5)
    career = rng.randint(2, 5)
    wealth = rng.randint(2, 5)
    health = rng.randint(3, 5)
    
    lucky_numbers = sorted(rng.sample(range(1, 50), 3))
    
    colors = ['红色', '橙色', '黄色', '绿色', '蓝色', '紫色', '粉色', '白色', '黑色', '金色', '银色']
    lucky_color = rng.choice(colors)
    
    directions = ['正东', '正南', '正西', '正北', '东南', '东北', '西南', '西北']
    lucky_direction = rng.choice(directions)
    
    hours = ['子时(23-01)', '丑时(01-03)', '寅时(03-05)', '卯时(05-07)', 
             '辰时(07-09)', '巳时(09-11)', '午时(11-13)', '未时(13-15)',
             '申时(15-17)', '酉时(17-19)', '戌时(19-21)', '亥时(21-23)']
    lucky_time = rng.choice(hours)
    
    tips = [
        '今日适合静心思考，把握机会。',
        '与人为善，好运自然来。',
        '保持积极心态，事事顺利。',
        '注意休息，身体是革命的本钱。',
        '把握当下，未来可期。',
        '今日宜动中求静，稳中求进。',
        '多倾听他人意见，会有意外收获。',
        '保持微笑，好运加倍。'
    ]
    tip = rng.choice(tips)
    
    zodiac_info = ZODIAC_SIGNS.get(zodiac, {})
    animal = get_zodiac_animal(datetime.now().year)
    animal_info = ZODIAC_ANIMALS.get(animal, {})
    
    result = {
        'date': today,
        'zodiac': zodiac,
        'zodiac_icon': zodiac_info.get('icon', ''),
        'animal': animal,
        'overall': {'level': overall, 'stars': get_stars(overall)},
        'love': {'level': love, 'stars': get_stars(love)},
        'career': {'level': career, 'stars': get_stars(career)},
        'wealth': {'level': wealth, 'stars': get_stars(wealth)},
        'health': {'level': health, 'stars': get_stars(health)},
        'lucky_numbers': lucky_numbers,
        'lucky_color': lucky_color,
        'lucky_direction': lucky_direction,
        'lucky_time': lucky_time,
        'tip': tip,
        'animal_fortune': animal_info.get('fortune_today', '运势平稳')
    }
    
    conn = get_db()
    c = conn.cursor()
    c.execute('INSERT INTO history (type, data) VALUES (?, ?)',
              ('daily_fortune', json.dumps(result, ensure_ascii=False)))
    conn.commit()
    conn.close()
    
    return jsonify(result)


@app.route('/api/tarot/shuffle', methods=['POST'])
def tarot_shuffle():
    data = request.json
    seed = data.get('seed', datetime.now().timestamp())
    
    all_cards = []
    for card in TAROT_CARDS:
        all_cards.append({**card, 'reversed': False})
        all_cards.append({**card, 'reversed': True})
    
    shuffled = shuffle_from_seed(hash(str(seed)), all_cards)
    
    return jsonify({'cards': shuffled})


@app.route('/api/tarot/draw', methods=['POST'])
def tarot_draw():
    data = request.json
    count = data.get('count', 1)
    spread_type = data.get('spread_type', 'single')
    user_id = data.get('user_id', 'default')
    
    all_cards = []
    for card in TAROT_CARDS:
        all_cards.append({**card, 'reversed': False})
        all_cards.append({**card, 'reversed': True})
    
    shuffled = shuffle_from_seed(datetime.now().timestamp(), all_cards)
    drawn = shuffled[:count]
    
    positions = []
    if spread_type == 'single':
        positions = ['今日运势']
    elif spread_type == 'three':
        positions = ['过去', '现在', '未来']
    
    result = []
    for i, card in enumerate(drawn):
        result.append({
            'name': card['name'],
            'image': card.get('image', ''),
            'reversed': card['reversed'],
            'position': positions[i] if i < len(positions) else f'第{i+1}张',
            'meaning': card['negative'] if card['reversed'] else card['positive'],
            'description': card.get('description', '')
        })
    
    record = {'spread_type': spread_type, 'cards': result}
    conn = get_db()
    c = conn.cursor()
    c.execute('INSERT INTO history (type, data) VALUES (?, ?)',
              ('tarot', json.dumps(record, ensure_ascii=False)))
    conn.commit()
    conn.close()
    
    return jsonify({'cards': result})


@app.route('/api/tarot/cards', methods=['GET'])
def tarot_cards():
    return jsonify({'cards': TAROT_CARDS})


@app.route('/api/fortune-stick', methods=['POST'])
def fortune_stick():
    data = request.json
    user_id = data.get('user_id', 'default')
    
    rng = random.Random(datetime.now().timestamp())
    fortune = rng.choice(FORTUNES)
    
    result = {
        'level': fortune['level'],
        'poem': fortune['poem'],
        'interpretation': fortune['interpretation'],
        'advice': fortune['advice']
    }
    
    conn = get_db()
    c = conn.cursor()
    c.execute('INSERT INTO history (type, data) VALUES (?, ?)',
              ('fortune_stick', json.dumps(result, ensure_ascii=False)))
    conn.commit()
    conn.close()
    
    return jsonify(result)


@app.route('/api/dream', methods=['POST'])
def dream_interpretation():
    data = request.json
    keyword = data.get('keyword', '')
    
    results = []
    for dream in DREAMS:
        if keyword in dream['keyword'] or dream['keyword'] in keyword:
            results.append(dream)
    
    if not results:
        results = [{'keyword': keyword, 'meaning': '此梦预示着变化，保持平常心应对即可。', 'category': '其他'}]
    
    return jsonify({'results': results})


@app.route('/api/dreams/common', methods=['GET'])
def common_dreams():
    return jsonify({'dreams': DREAMS[:20]})


@app.route('/api/five-elements', methods=['POST'])
def five_elements():
    data = request.json
    date_str = data.get('date', datetime.now().strftime('%Y-%m-%d'))
    
    dt = datetime.strptime(date_str, '%Y-%m-%d')
    day_of_week = dt.weekday()
    
    elements = ['木', '火', '土', '金', '水']
    day_element = elements[day_of_week % 5]
    
    lucky_colors_map = {
        '木': ['绿色', '青色'],
        '火': ['红色', '紫色'],
        '土': ['黄色', '棕色'],
        '金': ['白色', '金色'],
        '水': ['黑色', '蓝色']
    }
    
    avoid_colors_map = {
        '木': ['白色', '金色'],
        '火': ['黑色', '蓝色'],
        '土': ['绿色', '青色'],
        '金': ['红色', '紫色'],
        '水': ['黄色', '棕色']
    }
    
    result = {
        'date': date_str,
        'day_element': day_element,
        'element_desc': f'今日五行属{day_element}',
        'lucky_colors': lucky_colors_map.get(day_element, []),
        'avoid_colors': avoid_colors_map.get(day_element, []),
        'clothing_advice': f'今日建议穿{lucky_colors_map.get(day_element, [])[0]}色系衣物，有助运势提升。'
    }
    
    return jsonify(result)


@app.route('/api/history', methods=['GET'])
def get_history():
    limit = request.args.get('limit', 20, type=int)
    htype = request.args.get('type', '')
    
    conn = get_db()
    c = conn.cursor()
    
    if htype:
        c.execute('SELECT * FROM history WHERE type = ? ORDER BY id DESC LIMIT ?', (htype, limit))
    else:
        c.execute('SELECT * FROM history ORDER BY id DESC LIMIT ?', (limit,))
    
    rows = c.fetchall()
    conn.close()
    
    result = []
    for row in rows:
        try:
            data = json.loads(row['data'])
        except:
            data = row['data']
        result.append({
            'id': row['id'],
            'type': row['type'],
            'data': data,
            'created_at': row['created_at']
        })
    
    return jsonify({'history': result})


@app.route('/api/history/<int:hid>', methods=['DELETE'])
def delete_history(hid):
    conn = get_db()
    c = conn.cursor()
    c.execute('DELETE FROM history WHERE id = ?', (hid,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})


@app.route('/api/history', methods=['DELETE'])
def clear_history():
    conn = get_db()
    c = conn.cursor()
    c.execute('DELETE FROM history')
    conn.commit()
    conn.close()
    return jsonify({'success': True})


@app.route('/api/zodiac-signs', methods=['GET'])
def zodiac_signs():
    signs = []
    for name, info in ZODIAC_SIGNS.items():
        signs.append({'name': name, 'icon': info.get('icon', ''), 'date_range': info.get('date_range', '')})
    return jsonify({'signs': signs})


if __name__ == '__main__':
    init_db()
    print('🚀 运势占卜后端服务启动中...')
    print('📡 服务地址: http://localhost:5000')
    print('💡 按 Ctrl+C 停止服务')
    print()
    import sys
    sys.stdout.flush()
    app.run(host='0.0.0.0', port=5000, debug=False)
