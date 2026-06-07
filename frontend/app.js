const { createApp, ref, onMounted, computed } = Vue;

const API_BASE = 'http://localhost:5000/api';

const app = createApp({
    setup() {
        const currentTab = ref('daily');
        const loading = ref(false);
        
        const tabs = [
            { id: 'daily', name: '每日运势', icon: '🌟' },
            { id: 'tarot', name: '塔罗占卜', icon: '🎴' },
            { id: 'fortune', name: '求签', icon: '🎋' },
            { id: 'dream', name: '解梦', icon: '🌙' },
            { id: 'wuxing', name: '五行', icon: '☯️' },
            { id: 'history', name: '历史', icon: '📋' }
        ];

        const zodiacSigns = ref([]);
        const selectedZodiac = ref('白羊座');
        const dailyFortune = ref(null);

        const tarotSpread = ref('single');
        const shuffling = ref(false);
        const tarotResult = ref(null);
        const shuffledCards = ref([]);

        const stickShaking = ref(false);
        const stickResult = ref(null);

        const dreamKeyword = ref('');
        const dreamResults = ref([]);
        const commonDreams = ref([]);

        const wuxingDate = ref(new Date().toISOString().split('T')[0]);
        const wuxingResult = ref(null);

        const historyList = ref([]);
        const historyFilter = ref('');

        const loadZodiacSigns = async () => {
            try {
                const res = await fetch(`${API_BASE}/zodiac-signs`);
                const data = await res.json();
                zodiacSigns.value = data.signs;
            } catch (e) {
                console.error('加载星座失败', e);
            }
        };

        const getDailyFortune = async () => {
            loading.value = true;
            try {
                const res = await fetch(`${API_BASE}/daily-fortune`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ zodiac: selectedZodiac.value })
                });
                dailyFortune.value = await res.json();
            } catch (e) {
                alert('获取运势失败，请确保后端已启动');
            }
            loading.value = false;
        };

        const shuffleCards = async () => {
            shuffling.value = true;
            tarotResult.value = null;
            setTimeout(() => {
                shuffling.value = false;
            }, 1500);
        };

        const drawTarot = async () => {
            try {
                const count = tarotSpread.value === 'three' ? 3 : 1;
                const res = await fetch(`${API_BASE}/tarot/draw`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ count, spread_type: tarotSpread.value })
                });
                const data = await res.json();
                tarotResult.value = data.cards;
            } catch (e) {
                alert('抽牌失败，请确保后端已启动');
            }
        };

        const shakeStick = async () => {
            stickShaking.value = true;
            stickResult.value = null;
            setTimeout(async () => {
                try {
                    const res = await fetch(`${API_BASE}/fortune-stick`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({})
                    });
                    stickResult.value = await res.json();
                } catch (e) {
                    alert('摇签失败，请确保后端已启动');
                }
                stickShaking.value = false;
            }, 1500);
        };

        const getStickLevelClass = (level) => {
            if (level.includes('上上')) return 'level-top';
            if (level.includes('上')) return 'level-good';
            if (level.includes('中') || level.includes('平')) return 'level-mid';
            return 'level-low';
        };

        const shareStick = () => {
            if (stickResult.value) {
                const text = `【${stickResult.value.level}】\n${stickResult.value.poem}\n解签：${stickResult.value.interpretation}`;
                if (navigator.clipboard) {
                    navigator.clipboard.writeText(text);
                    alert('签文已复制到剪贴板');
                } else {
                    alert(text);
                }
            }
        };

        const loadCommonDreams = async () => {
            try {
                const res = await fetch(`${API_BASE}/dreams/common`);
                const data = await res.json();
                commonDreams.value = data.dreams;
            } catch (e) {
                console.error('加载常见梦境失败', e);
            }
        };

        const searchDream = async () => {
            if (!dreamKeyword.value) {
                dreamResults.value = [];
                return;
            }
            try {
                const res = await fetch(`${API_BASE}/dream`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ keyword: dreamKeyword.value })
                });
                const data = await res.json();
                dreamResults.value = data.results;
            } catch (e) {
                alert('解梦失败，请确保后端已启动');
            }
        };

        const getFiveElements = async () => {
            try {
                const res = await fetch(`${API_BASE}/five-elements`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ date: wuxingDate.value })
                });
                wuxingResult.value = await res.json();
            } catch (e) {
                alert('查询五行失败，请确保后端已启动');
            }
        };

        const loadHistory = async () => {
            try {
                const url = historyFilter.value 
                    ? `${API_BASE}/history?type=${historyFilter.value}&limit=50`
                    : `${API_BASE}/history?limit=50`;
                const res = await fetch(url);
                const data = await res.json();
                historyList.value = data.history;
            } catch (e) {
                console.error('加载历史失败', e);
            }
        };

        const deleteHistory = async (id) => {
            if (!confirm('确定删除这条记录吗？')) return;
            try {
                await fetch(`${API_BASE}/history/${id}`, { method: 'DELETE' });
                loadHistory();
            } catch (e) {
                alert('删除失败');
            }
        };

        const clearAllHistory = async () => {
            if (!confirm('确定清空所有历史记录吗？')) return;
            try {
                await fetch(`${API_BASE}/history`, { method: 'DELETE' });
                loadHistory();
            } catch (e) {
                alert('清空失败');
            }
        };

        const getHistoryTypeName = (type) => {
            const map = {
                'daily_fortune': '每日运势',
                'tarot': '塔罗占卜',
                'fortune_stick': '签文'
            };
            return map[type] || type;
        };

        onMounted(() => {
            loadZodiacSigns();
            loadCommonDreams();
            getFiveElements();
        });

        return {
            currentTab,
            tabs,
            loading,
            zodiacSigns,
            selectedZodiac,
            dailyFortune,
            getDailyFortune,
            tarotSpread,
            shuffling,
            tarotResult,
            shuffleCards,
            drawTarot,
            stickShaking,
            stickResult,
            shakeStick,
            getStickLevelClass,
            shareStick,
            dreamKeyword,
            dreamResults,
            commonDreams,
            searchDream,
            loadCommonDreams,
            wuxingDate,
            wuxingResult,
            getFiveElements,
            historyList,
            historyFilter,
            loadHistory,
            deleteHistory,
            clearAllHistory,
            getHistoryTypeName
        };
    }
});

app.mount('#app');
