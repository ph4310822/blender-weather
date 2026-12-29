/* Xiaohongshu MiniTool Offline 3D Weather App (Chrome 61 / ES2017 compatible) */
(function () {
  'use strict';

  var THREE = window.__XHS_THREE__;
  if (!THREE) {
    var ls = document.getElementById('loader-sub');
    if (ls) ls.textContent = '图形引擎加载失败，请重试';
    return;
  }

  var OrbitControls = THREE.OrbitControls;
  var RoomEnvironment = THREE.RoomEnvironment;

  // -------------------------------------------------------------------------
  // 1. Xiaohongshu Platform API Helpers (Version-Gated per Official Spec §3.6)
  // -------------------------------------------------------------------------
  function readBuildVersion(launchOptions) {
    var env = launchOptions && launchOptions.miniToolEnv;
    var val = env && env.buildVersion;
    if (typeof val !== 'number' && typeof val !== 'string') return null;
    if (!/^[1-9]\d{6,}$/.test(String(val))) return null;
    var num = Number(val);
    return Number.isSafeInteger(num) ? num : null;
  }

  var cachedBuildVersion = undefined;
  async function getBuildVersion() {
    if (cachedBuildVersion !== undefined) return cachedBuildVersion;
    var xhs = window.xhs;
    var syncVer = readBuildVersion(xhs && xhs.launchOptions);
    if (syncVer !== null) {
      cachedBuildVersion = syncVer;
      return syncVer;
    }
    var mt = xhs && xhs.miniTool;
    if (!mt || typeof mt.getLaunchOptions !== 'function') {
      cachedBuildVersion = null;
      return null;
    }
    try {
      var opts = await mt.getLaunchOptions();
      cachedBuildVersion = readBuildVersion(opts);
      return cachedBuildVersion;
    } catch (e) {
      cachedBuildVersion = null;
      return null;
    }
  }

  function getClientVersion(buildVersion) {
    return Number.isSafeInteger(buildVersion) && buildVersion > 0
      ? Math.floor(buildVersion / 1000)
      : null;
  }

  function isClientVersionAtLeast(buildVersion, minVer) {
    var cv = getClientVersion(buildVersion);
    return cv !== null && cv >= minVer;
  }

  async function getMiniToolForClient(minVer, methods) {
    var bv = await getBuildVersion();
    if (!isClientVersionAtLeast(bv, minVer)) return null;
    var mt = window.xhs && window.xhs.miniTool;
    if (!mt) return null;
    for (var i = 0; i < methods.length; i++) {
      if (typeof mt[methods[i]] !== 'function') return null;
    }
    return mt;
  }

  function applyWindowLayoutInfo(info) {
    if (!info || !info.safeArea) return;
    var safeTop = typeof info.safeArea.top === 'number' ? info.safeArea.top : 0;
    var mb = info.menuButtons || {};
    var isVis = function (r) { return r && r.width > 0 && r.height > 0; };
    var rects = isVis(mb.capsule)
      ? [mb.capsule]
      : [mb.back, mb.me, mb.share].filter(isVis);
    var contentTop = safeTop;
    for (var i = 0; i < rects.length; i++) {
      if (rects[i].bottom > contentTop) contentTop = rects[i].bottom;
    }
    document.documentElement.style.setProperty('--content-top', Math.round(contentTop + 8) + 'px');
    var winH = typeof info.windowHeight === 'number' ? info.windowHeight : window.innerHeight;
    var safeBot = typeof info.safeArea.bottom === 'number' ? info.safeArea.bottom : winH;
    var botInset = Math.max(0, winH - safeBot);
    document.documentElement.style.setProperty('--content-bottom', Math.round(botInset + 12) + 'px');
  }

  async function syncWindowInfo() {
    var xhs = window.xhs;
    var snap = xhs && xhs.launchOptions && xhs.launchOptions.miniToolEnv && xhs.launchOptions.miniToolEnv.windowInfo;
    if (snap) applyWindowLayoutInfo(snap);
    var mt = await getMiniToolForClient(9490, ['getWindowInfo']);
    if (!mt) return;
    try {
      var info = await mt.getWindowInfo();
      applyWindowLayoutInfo(info);
    } catch (e) {
      // Ignore outside container
    }
  }

  async function xhsVibrateLight() {
    var mt = await getMiniToolForClient(9500, ['vibrateShort']);
    if (!mt) return;
    try {
      await mt.vibrateShort({ type: 'light' });
    } catch (e) {
      // Ignore
    }
  }

  async function xhsReadSavedCity() {
    var mt = await getMiniToolForClient(9460, ['getStorage']);
    if (!mt) return null;
    try {
      var res = await mt.getStorage({ key: 'xhs_weather_last_city' });
      if (!res || res.data === null || res.data === '' || res.data === undefined) return null;
      var parsed = JSON.parse(res.data);
      return parsed && typeof parsed.slug === 'string' ? parsed.slug : null;
    } catch (e) {
      return null;
    }
  }

  async function xhsSaveCity(slug) {
    var mt = await getMiniToolForClient(9460, ['setStorage']);
    if (!mt) return false;
    try {
      var res = await mt.setStorage({
        key: 'xhs_weather_last_city',
        data: JSON.stringify({ slug: slug }),
      });
      return !!(res && res.errMsg === 'setStorage:ok');
    } catch (e) {
      return false;
    }
  }

  // -------------------------------------------------------------------------
  // 2. City Metadata & Weather Helpers
  // -------------------------------------------------------------------------
  var PED_PATHS_RIGHT = [
    { a: [-3.55, 0, 3.60], b: [-2.45, 0, 3.60], speed: 0.24 },
    { a: [-1.35, 0, 3.24], b: [ 0.65, 0, 3.24], speed: 0.27 },
    { a: [-0.90, 0, 1.08], b: [ 0.85, 0, 1.08], speed: 0.22 },
    { a: [ 3.06, 0, 2.35], b: [ 3.06, 0, 0.35], speed: 0.25 },
    { a: [ 3.06, 0,-0.22], b: [ 3.06, 0,-2.15], speed: 0.23 },
  ];
  var PED_PATHS_LEFT = [
    { a: [-3.58, 0, 3.62], b: [-3.18, 0, 3.62], speed: 0.22 },
    { a: [-1.35, 0, 3.22], b: [ 0.65, 0, 3.22], speed: 0.26 },
    { a: [-1.02, 0, 1.10], b: [ 0.85, 0, 1.10], speed: 0.22 },
    { a: [ 3.06, 0, 2.45], b: [ 3.06, 0, 1.38], speed: 0.24 },
    { a: [ 3.06, 0,-0.20], b: [ 3.06, 0,-2.05], speed: 0.23 },
  ];

  var CITY_SPECS = [
    { slug: 'shenzhen',  nameCn: '深圳', nameEn: 'Shenzhen',  lat: 22.5431, lon: 114.0579, shelter: 'right', tall: false, accent: 0x2cd2ff, side: 0xff4da6, baseTemp: 20 },
    { slug: 'shanghai',  nameCn: '上海', nameEn: 'Shanghai',  lat: 31.2304, lon: 121.4737, shelter: 'left',  tall: true,  accent: 0xff3b9c, side: 0x33d6ff, baseTemp: 11 },
    { slug: 'beijing',   nameCn: '北京', nameEn: 'Beijing',   lat: 39.9042, lon: 116.4074, shelter: 'right', tall: false, accent: 0xffc845, side: 0xff6b35, baseTemp: 2 },
    { slug: 'guangzhou', nameCn: '广州', nameEn: 'Guangzhou', lat: 23.1291, lon: 113.2644, shelter: 'right', tall: true,  accent: 0xff45a8, side: 0x36e6b8, baseTemp: 19 },
    { slug: 'hongkong',  nameCn: '香港', nameEn: 'Hong Kong', lat: 22.3193, lon: 114.1694, shelter: 'right', tall: true,  accent: 0x33d6ff, side: 0xff3d9e, baseTemp: 20 },
    { slug: 'macau',     nameCn: '澳门', nameEn: 'Macau',     lat: 22.1987, lon: 113.5439, shelter: 'left',  tall: true,  accent: 0xffc845, side: 0xff4d9e, baseTemp: 19 },
    { slug: 'chongqing', nameCn: '重庆', nameEn: 'Chongqing', lat: 29.5630, lon: 106.5516, shelter: 'right', tall: true,  accent: 0xffaa22, side: 0x22d4ff, baseTemp: 11 },
    { slug: 'chengdu',   nameCn: '成都', nameEn: 'Chengdu',   lat: 30.5728, lon: 104.0668, shelter: 'right', tall: true,  accent: 0x28d6ff, side: 0xff4da6, baseTemp: 10 },
    { slug: 'hangzhou',  nameCn: '杭州', nameEn: 'Hangzhou',  lat: 30.2741, lon: 120.1551, shelter: 'left',  tall: true,  accent: 0xff3d9e, side: 0x22d6ff, baseTemp: 11 },
    { slug: 'suzhou',    nameCn: '苏州', nameEn: 'Suzhou',    lat: 31.2990, lon: 120.5853, shelter: 'left',  tall: true,  accent: 0x33d6ff, side: 0xffd154, baseTemp: 10 },
    { slug: 'wuhan',     nameCn: '武汉', nameEn: 'Wuhan',     lat: 30.5928, lon: 114.3055, shelter: 'right', tall: true,  accent: 0xf0b524, side: 0xe84a7f, baseTemp: 9 },
    { slug: 'nanjing',   nameCn: '南京', nameEn: 'Nanjing',   lat: 32.0603, lon: 118.7969, shelter: 'left',  tall: true,  accent: 0xff3d9e, side: 0xf5c638, baseTemp: 9 },
    { slug: 'xian',      nameCn: '西安', nameEn: 'Xian',      lat: 34.3416, lon: 108.9398, shelter: 'left',  tall: true,  accent: 0xffc438, side: 0xff4d2e, baseTemp: 5 },
    { slug: 'changsha',  nameCn: '长沙', nameEn: 'Changsha',  lat: 28.2282, lon: 112.9388, shelter: 'right', tall: true,  accent: 0xff3d9e, side: 0x33d6ff, baseTemp: 11 },
    { slug: 'tianjin',   nameCn: '天津', nameEn: 'Tianjin',   lat: 39.0842, lon: 117.2009, shelter: 'right', tall: true,  accent: 0x33d6ff, side: 0xf5c23b, baseTemp: 3 },
    { slug: 'qingdao',   nameCn: '青岛', nameEn: 'Qingdao',   lat: 36.0671, lon: 120.3826, shelter: 'right', tall: true,  accent: 0x33d6ff, side: 0xe89e22, baseTemp: 6 },
    { slug: 'ningbo',    nameCn: '宁波', nameEn: 'Ningbo',    lat: 29.8683, lon: 121.5440, shelter: 'left',  tall: true,  accent: 0x33d6ff, side: 0xf0c240, baseTemp: 12 },
    { slug: 'wuxi',      nameCn: '无锡', nameEn: 'Wuxi',      lat: 31.4912, lon: 120.3119, shelter: 'left',  tall: true,  accent: 0x33d6ff, side: 0xf58ab0, baseTemp: 10 },
    { slug: 'zhengzhou', nameCn: '郑州', nameEn: 'Zhengzhou', lat: 34.7466, lon: 113.6254, shelter: 'left',  tall: true,  accent: 0xffc845, side: 0x168c5e, baseTemp: 5 },
    { slug: 'fuzhou',    nameCn: '福州', nameEn: 'Fuzhou',    lat: 26.0745, lon: 119.2965, shelter: 'right', tall: true,  accent: 0x33d6ff, side: 0xffc845, baseTemp: 16 },
    { slug: 'jinan',     nameCn: '济南', nameEn: 'Jinan',     lat: 36.6512, lon: 117.1201, shelter: 'left',  tall: true,  accent: 0xffb838, side: 0x2cc9ff, baseTemp: 4 },
    { slug: 'hefei',     nameCn: '合肥', nameEn: 'Hefei',     lat: 31.8206, lon: 117.2272, shelter: 'right', tall: true,  accent: 0x33d6ff, side: 0xff4da6, baseTemp: 8 },
  ];

  var CITIES = {};
  for (var ci = 0; ci < CITY_SPECS.length; ci++) {
    var sp = CITY_SPECS[ci];
    CITIES[sp.slug] = {
      slug: sp.slug,
      nameCn: sp.nameCn,
      nameEn: sp.nameEn,
      lat: sp.lat,
      lon: sp.lon,
      shelter: sp.shelter,
      tall: sp.tall,
      accent: sp.accent,
      side: sp.side,
      baseTemp: sp.baseTemp,
      shelterLightPos: sp.shelter === 'left' ? [-2.25, 0.62, 3.25] : [3.28, 0.62, -1.08],
      pedPaths: sp.shelter === 'left' ? PED_PATHS_LEFT : PED_PATHS_RIGHT,
    };
  }

  function mapWmoToCondition(code, cloudCover) {
    var cc = typeof cloudCover === 'number' ? cloudCover : 15;
    if (code >= 95) return { mode: 'storm', label: '雷阵雨', icon: '⛈' };
    if ((code >= 71 && code <= 77) || code === 85 || code === 86) {
      return { mode: 'snow', label: code >= 75 ? '大雪' : '小雪', icon: '❄' };
    }
    if (code >= 80 && code <= 82) return { mode: 'rain', label: '阵雨', icon: '🌧' };
    if (code >= 61 && code <= 67) return { mode: 'rain', label: code >= 63 ? '中雨' : '小雨', icon: '🌧' };
    if (code >= 51 && code <= 57) return { mode: 'rain', label: '毛毛雨', icon: '🌦' };
    if (code === 45 || code === 48) return { mode: 'fog', label: '有雾', icon: '🌫' };
    if (code === 3) return { mode: 'cloudy', label: '阴', icon: '☁' };
    if (code === 2) return { mode: 'cloudy', label: '多云', icon: '⛅' };
    if (code === 1) return { mode: cc > 55 ? 'cloudy' : 'clear', label: '晴间多云', icon: '🌤' };
    return { mode: cc > 70 ? 'cloudy' : 'clear', label: '晴朗', icon: '☀' };
  }

  function pad2(n) {
    return n < 10 ? '0' + n : '' + n;
  }

  function getBeijingClock() {
    var now = new Date();
    // Asia/Shanghai is UTC+8 without DST (100% Chrome 61 safe without Intl timeZone bugs)
    var utcMs = now.getTime() + now.getTimezoneOffset() * 60000;
    var bj = new Date(utcMs + 8 * 3600000);
    var y = bj.getFullYear();
    var mo = bj.getMonth() + 1;
    var d = bj.getDate();
    var h = bj.getHours();
    var m = bj.getMinutes();
    var hoursFloat = h + m / 60;
    var timeVal = (((hoursFloat - 6) % 24) + 24) % 24 / 24;
    var dateStr = y + '-' + pad2(mo) + '-' + pad2(d);
    return { y: y, mo: mo, d: d, h: h, m: m, timeVal: timeVal, dateStr: dateStr };
  }

  function formatTime24(timeVal, exact) {
    var t = THREE.MathUtils.clamp(timeVal, 0, 1);
    var totalMins = Math.round(((t * 24 + 6) % 24) * 60);
    var h24 = Math.floor(totalMins / 60) % 24;
    var mins = exact ? (totalMins % 60) : (Math.floor((totalMins % 60) / 10) * 10);
    return pad2(h24) + ':' + pad2(mins);
  }

  function formatDayPillLabel(dateStr, todayStr) {
    if (dateStr === todayStr) return '今天';
    var parts = dateStr.split('-');
    var dt = new Date(Number(parts[0]), Number(parts[1]) - 1, Number(parts[2]));
    var tParts = todayStr.split('-');
    var todayDt = new Date(Number(tParts[0]), Number(tParts[1]) - 1, Number(tParts[2]));
    var diff = Math.round((dt.getTime() - todayDt.getTime()) / 86400000);
    if (diff === 1) return '明天';
    if (diff === -1) return '昨天';
    var wd = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'][dt.getDay()];
    return wd + ' ' + Number(parts[1]) + '/' + Number(parts[2]);
  }

  function haversineKm(lat1, lon1, lat2, lon2) {
    var R = 6371;
    var dLat = (lat2 - lat1) * Math.PI / 180;
    var dLon = (lon2 - lon1) * Math.PI / 180;
    var s1 = Math.sin(dLat / 2);
    var s2 = Math.sin(dLon / 2);
    var a = s1 * s1 + Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) * s2 * s2;
    return 2 * R * Math.asin(Math.sqrt(a));
  }

  // -------------------------------------------------------------------------
  // 3. Preloaded 14-Day Forecast Engine + Climate Fallback
  // -------------------------------------------------------------------------
  var WEATHER_DB = window.__WEATHER_14D__ || null;

  function getPreloadedDays() {
    if (!WEATHER_DB || !WEATHER_DB.days || WEATHER_DB.days.length === 0) return [];
    // Skip yesterday (index 0) for the 14-day picker if today is >= index 1, keeping 14 days
    var clk = getBeijingClock();
    var idx = WEATHER_DB.days.indexOf(clk.dateStr);
    if (idx > 0) return WEATHER_DB.days.slice(idx);
    return WEATHER_DB.days.slice(1);
  }

  function findDayIndexInDB(dateStr) {
    if (!WEATHER_DB || !WEATHER_DB.days) return -1;
    return WEATHER_DB.days.indexOf(dateStr);
  }

  function getCitySample(slug, dateStr, timeVal) {
    var city = CITIES[slug] || CITIES.shenzhen;
    var totalHoursFrom6 = THREE.MathUtils.clamp(timeVal, 0, 1) * 24;
    var hOffset = Math.floor(totalHoursFrom6);
    var frac = totalHoursFrom6 - hOffset;
    var h24 = (6 + hOffset) % 24;

    if (WEATHER_DB && WEATHER_DB.cities && WEATHER_DB.cities[slug]) {
      var dIdx = findDayIndexInDB(dateStr);
      if (dIdx >= 0) {
        var cd = WEATHER_DB.cities[slug];
        // Slider maps [0..1] to 06:00 of selected day through 06:00 of next day
        var slot0 = Math.min(cd.t.length - 1, Math.max(0, dIdx * 24 + 6 + hOffset));
        var slot1 = Math.min(cd.t.length - 1, slot0 + 1);
        var pick = frac < 0.5 ? slot0 : slot1;
        var temp = Math.round(cd.t[slot0] + (cd.t[slot1] - cd.t[slot0]) * frac);
        var apparent = Math.round(cd.a[slot0] + (cd.a[slot1] - cd.a[slot0]) * frac);
        var humidity = Math.round(cd.hu[slot0] + (cd.hu[slot1] - cd.hu[slot0]) * frac);
        var wind = Math.round(cd.w[slot0] + (cd.w[slot1] - cd.w[slot0]) * frac);
        var cloudCover = Math.round(cd.cl[slot0] + (cd.cl[slot1] - cd.cl[slot0]) * frac);
        var precipProb = cd.pp[pick] || 0;
        var wmo = mapWmoToCondition(cd.c[pick], cloudCover);
        var hi = cd.dmax[dIdx];
        var lo = cd.dmin[dIdx];
        var dayWmo = mapWmoToCondition(cd.dc[dIdx], 30);
        return {
          isPreloaded: true,
          dateStr: dateStr,
          h24: h24,
          temp: temp,
          apparent: apparent,
          humidity: humidity,
          wind: wind,
          cloudCover: cloudCover,
          precipProb: precipProb,
          mode: wmo.mode,
          label: wmo.label,
          hi: hi,
          lo: lo,
          summary: dayWmo.label + ' · 最高 ' + hi + '° / 最低 ' + lo + '°（14天本地预报）',
        };
      }
    }

    // Seasonal fallback if opened outside 14-day window
    var diur = -Math.cos(((h24 - 14) / 24) * Math.PI * 2) * 4.2;
    var tempF = Math.round(city.baseTemp + diur);
    return {
      isPreloaded: false,
      dateStr: dateStr,
      h24: h24,
      temp: tempF,
      apparent: tempF - 1,
      humidity: 58,
      wind: 10,
      cloudCover: 20,
      precipProb: 0,
      mode: 'clear',
      label: '晴朗',
      hi: city.baseTemp + 4,
      lo: city.baseTemp - 4,
      summary: '离线气候参考 · 最高 ' + (city.baseTemp + 4) + '° / 最低 ' + (city.baseTemp - 4) + '°',
    };
  }

  function getQuickCityTemp(slug, dateStr) {
    var clk = getBeijingClock();
    return getCitySample(slug, dateStr, clk.timeVal).temp;
  }

  // -------------------------------------------------------------------------
  // 4. DOM Refs & Toast
  // -------------------------------------------------------------------------
  var stage = document.getElementById('stage');
  var loaderEl = document.getElementById('loader');
  var loaderRing = document.getElementById('loader-ring');
  var loaderCity = document.getElementById('loader-city');
  var loaderSub = document.getElementById('loader-sub');
  var loaderRetry = document.getElementById('loader-retry');
  var fallbackEl = document.getElementById('webgl-fallback');
  var fallbackCityEl = document.getElementById('fallback-city');
  var fallbackTempEl = document.getElementById('fallback-temp');
  var fallbackDescEl = document.getElementById('fallback-desc');
  var fallbackRetryBtn = document.getElementById('fallback-retry');
  var toastEl = document.getElementById('toast');
  var cityNameEl = document.getElementById('city-name');
  var cityTriggerBtn = document.getElementById('city-trigger');
  var cityLoadingDot = document.getElementById('city-loading-dot');
  var tempHeroEl = document.getElementById('temp-hero');
  var tempSubEl = document.getElementById('temp-sub');
  var tempDetailEl = document.getElementById('temp-detail');
  var forecastSummaryEl = document.getElementById('forecast-summary');
  var daysStripEl = document.getElementById('days-strip');
  var timeReadoutEl = document.getElementById('time-readout');
  var returnNowBtn = document.getElementById('return-now-btn');
  var timeSlider = document.getElementById('time-slider');
  var arcOrbEl = document.getElementById('arc-orb');
  var playBtn = document.getElementById('play-btn');
  var playText = document.getElementById('play-text');
  var playIcon = document.getElementById('play-icon');
  var locateBtn = document.getElementById('locate-btn');
  var sheetLocateBtn = document.getElementById('sheet-locate-btn');
  var postcardBtn = document.getElementById('postcard-btn');
  var citySheetEl = document.getElementById('city-sheet');
  var citySearchEl = document.getElementById('city-search');
  var cityGridEl = document.getElementById('city-grid');
  var postcardModal = document.getElementById('postcard-modal');
  var postcardImg = document.getElementById('postcard-img');
  var postcardTitle = document.getElementById('postcard-title');
  var postcardHint = document.getElementById('postcard-hint');
  var postcardClose = document.getElementById('postcard-close');
  var saveAlbumBtn = document.getElementById('save-album-btn');
  var postNoteBtn = document.getElementById('post-note-btn');

  var toastTimer = null;
  function showToast(msg, ms) {
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
      toastEl.classList.remove('show');
    }, ms || 2400);
  }

  // -------------------------------------------------------------------------
  // 5. App State
  // -------------------------------------------------------------------------
  var preloadedDays = getPreloadedDays();
  var initClk = getBeijingClock();
  var defaultDate = preloadedDays.indexOf(initClk.dateStr) >= 0
    ? initClk.dateStr
    : (preloadedDays.length > 0 ? preloadedDays[0] : initClk.dateStr);

  var state = {
    citySlug: 'shenzhen',
    selectedDate: defaultDate,
    timeVal: initClk.timeVal,
    isLiveNow: defaultDate === initClk.dateStr,
    playingDay: false,
    playStartedLive: true,
    playStartVal: initClk.timeVal,
    playProgress: 0,
    nightFactor: 0,
    rainAmount: 0,
    stormAmount: 0,
    snowAmount: 0,
    fogAmount: 0,
    cloudyAmount: 0,
    lightningFlash: 0,
    nextLightningAt: 4.5,
    camAnim: null,
    firstLoadDone: false,
    isLocating: false,
    webglReady: false,
    contextLostCount: 0,
    lastPostcardDataUrl: '',
  };

  // -------------------------------------------------------------------------
  // 6. WebGL Renderer & Scene (Android Chrome 61 / WebGL1-Safe, No FBO Bloom)
  // -------------------------------------------------------------------------
  var renderer = null;
  var scene = null;
  var camera = null;
  var controls = null;
  var sceneFog = null;
  var skyCtx = null;
  var skyTex = null;
  var hemiLight = null;
  var sunLight = null;
  var fillLight = null;
  var lightningLight = null;
  var dioramaPivot = null;
  var nightLights = null;
  var streetPools = [];
  var contactShadow = null;
  var rainGeo = null;
  var rainMat = null;
  var rainSeeds = [];
  var ripplePool = [];
  var snowGeo = null;
  var snowMat = null;
  var snowSeeds = [];
  var currentDpr = Math.min(window.devicePixelRatio || 1, 1.5);
  var lastCanvasW = 0;
  var lastCanvasH = 0;
  var lastCanvasDpr = 0;
  var rafId = null;
  var isPageHidden = false;
  var slowFrameCount = 0;

  var RAIN_COUNT = 220;
  var RIPPLE_COUNT = 16;
  var SNOW_COUNT = 280;

  var viaductClipPlanes = [
    new THREE.Plane(new THREE.Vector3( 1, 0, 0), 3.70),
    new THREE.Plane(new THREE.Vector3(-1, 0, 0), 3.84),
  ];
  var roadClipPlanes = [
    new THREE.Plane(new THREE.Vector3( 1, 0,  0), 3.92),
    new THREE.Plane(new THREE.Vector3(-1, 0,  0), 3.92),
    new THREE.Plane(new THREE.Vector3( 0, 0,  1), 3.92),
    new THREE.Plane(new THREE.Vector3( 0, 0, -1), 3.92),
  ];

  function createGlowDecal(colorHex, size) {
    var c = document.createElement('canvas');
    c.width = 64;
    c.height = 64;
    var ctx = c.getContext('2d');
    var g = ctx.createRadialGradient(32, 32, 2, 32, 32, 31);
    g.addColorStop(0.0, 'rgba(255,255,255,0.75)');
    g.addColorStop(0.42, 'rgba(255,255,255,0.28)');
    g.addColorStop(1.0, 'rgba(255,255,255,0.0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 64, 64);
    var tex = new THREE.CanvasTexture(c);
    tex.generateMipmaps = false;
    tex.minFilter = THREE.LinearFilter;
    var mat = new THREE.MeshBasicMaterial({
      map: tex,
      color: colorHex,
      transparent: true,
      opacity: 0.0,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    var mesh = new THREE.Mesh(new THREE.PlaneGeometry(size, size), mat);
    mesh.rotation.x = -Math.PI / 2;
    return mesh;
  }

  function createSoftShadowPlane() {
    var c = document.createElement('canvas');
    c.width = 128;
    c.height = 128;
    var ctx = c.getContext('2d');
    var g = ctx.createRadialGradient(64, 64, 11, 64, 64, 61);
    g.addColorStop(0.0, 'rgba(18, 24, 42, 0.34)');
    g.addColorStop(0.45, 'rgba(18, 24, 42, 0.16)');
    g.addColorStop(0.78, 'rgba(18, 24, 42, 0.04)');
    g.addColorStop(1.0, 'rgba(18, 24, 42, 0.00)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 128, 128);
    var tex = new THREE.CanvasTexture(c);
    tex.generateMipmaps = false;
    tex.minFilter = THREE.LinearFilter;
    var mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, opacity: 0.88 });
    var mesh = new THREE.Mesh(new THREE.PlaneGeometry(11.8, 11.8), mat);
    mesh.rotation.x = -Math.PI / 2;
    mesh.position.set(0, -1.52, 0);
    return mesh;
  }

  function createSnowflakeTexture() {
    var c = document.createElement('canvas');
    c.width = 32;
    c.height = 32;
    var ctx = c.getContext('2d');
    var g = ctx.createRadialGradient(16, 16, 1, 16, 16, 15);
    g.addColorStop(0.0, 'rgba(255,255,255,1.0)');
    g.addColorStop(0.45, 'rgba(240,248,255,0.82)');
    g.addColorStop(1.0, 'rgba(255,255,255,0.0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 32, 32);
    var t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.generateMipmaps = false;
    t.minFilter = THREE.LinearFilter;
    return t;
  }

  function getHeroCamera(city) {
    var w = Math.max(1, window.innerWidth);
    var h = Math.max(1, window.innerHeight);
    var aspect = w / h;
    var narrowBoost = aspect < 1.05 ? Math.min(2.42, 1.24 / Math.max(0.45, aspect)) : 1.0;
    var baseDist = (city.tall ? 19.2 : 18.6) * narrowBoost;
    var baseY = (city.tall ? 14.6 : 14.2) * narrowBoost;
    var targetY = (city.tall ? 1.15 : 1.02) + (aspect < 0.85 ? 0.12 : 0.0);
    return {
      pos: new THREE.Vector3(baseDist, baseY, baseDist),
      target: new THREE.Vector3(-0.16, targetY, -0.15),
    };
  }

  function initWebGL() {
    if (renderer) return true;
    try {
      renderer = new THREE.WebGLRenderer({
        antialias: true,
        alpha: false,
        powerPreference: 'high-performance',
      });
    } catch (e) {
      return false;
    }

    renderer.setPixelRatio(currentDpr);
    renderer.setSize(window.innerWidth, window.innerHeight);
    lastCanvasW = window.innerWidth;
    lastCanvasH = window.innerHeight;
    lastCanvasDpr = currentDpr;

    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.04;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.localClippingEnabled = true;
    stage.innerHTML = '';
    stage.appendChild(renderer.domElement);

    scene = new THREE.Scene();
    sceneFog = new THREE.FogExp2(0xd5e7f5, 0.0);
    scene.fog = sceneFog;

    var skyCanvas = document.createElement('canvas');
    skyCanvas.width = 4;
    skyCanvas.height = 256;
    skyCtx = skyCanvas.getContext('2d');
    skyTex = new THREE.CanvasTexture(skyCanvas);
    skyTex.colorSpace = THREE.SRGBColorSpace;
    skyTex.generateMipmaps = false;
    skyTex.minFilter = THREE.LinearFilter;
    scene.background = skyTex;

    try {
      var pmrem = new THREE.PMREMGenerator(renderer);
      var envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
      scene.environment = envRT.texture;
      scene.environmentIntensity = 0.52;
      pmrem.dispose();
    } catch (e) {
      // Safe fallback without PMREM
    }

    camera = new THREE.PerspectiveCamera(28, window.innerWidth / Math.max(1, window.innerHeight), 0.2, 140);
    controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.065;
    controls.enablePan = false;
    controls.minDistance = 6.2;
    controls.maxDistance = 56.0;
    controls.maxPolarAngle = Math.PI * 0.485;
    controls.minPolarAngle = Math.PI * 0.12;
    controls.autoRotate = false;
    controls.addEventListener('start', function () { state.camAnim = null; });

    hemiLight = new THREE.HemisphereLight(0xdcebff, 0x8a7d72, 0.74);
    scene.add(hemiLight);

    sunLight = new THREE.DirectionalLight(0xfff4e0, 2.95);
    sunLight.position.set(-9.5, 13.8, 5.2);
    sunLight.castShadow = true;
    sunLight.shadow.mapSize.set(1024, 1024);
    sunLight.shadow.camera.near = 2.0;
    sunLight.shadow.camera.far = 38.0;
    var sc = 7.6;
    sunLight.shadow.camera.left = -sc;
    sunLight.shadow.camera.right = sc;
    sunLight.shadow.camera.top = sc;
    sunLight.shadow.camera.bottom = -sc;
    sunLight.shadow.bias = -0.0005;
    sunLight.shadow.normalBias = 0.025;
    sunLight.shadow.radius = 2.0;
    scene.add(sunLight);

    fillLight = new THREE.DirectionalLight(0xb8d6ff, 0.48);
    fillLight.position.set(10.0, 7.2, 6.0);
    scene.add(fillLight);

    lightningLight = new THREE.DirectionalLight(0xcce2ff, 0.0);
    lightningLight.position.set(6.0, 16.0, 8.0);
    scene.add(lightningLight);

    dioramaPivot = new THREE.Group();
    scene.add(dioramaPivot);

    nightLights = {
      shop:     new THREE.PointLight(0xff8e2b, 0.0, 4.8, 1.8),
      neonSide: new THREE.PointLight(0xff4da6, 0.0, 4.2, 1.9),
      cbdMain:  new THREE.PointLight(0x2cd2ff, 0.0, 6.0, 1.8),
      podium:   new THREE.PointLight(0xffe094, 0.0, 3.8, 2.0),
      lampL:    new THREE.PointLight(0xffdf9e, 0.0, 3.8, 1.8),
      lampR:    new THREE.PointLight(0xffdf9e, 0.0, 3.8, 1.8),
      shelter:  new THREE.PointLight(0x9ed8ff, 0.0, 3.0, 2.0),
      traffic:  new THREE.PointLight(0x24ff92, 0.0, 2.8, 2.0),
    };
    nightLights.shop.position.set(-0.15, 0.68, 1.38);
    nightLights.neonSide.position.set(-1.35, 1.65, 0.85);
    nightLights.cbdMain.position.set(-1.05, 3.30, -0.95);
    nightLights.podium.position.set(-2.35, 0.62, 0.95);
    nightLights.lampL.position.set(-3.35, 1.32, 2.60);
    nightLights.lampR.position.set( 2.65, 1.32, 0.15);
    nightLights.shelter.position.set( 3.28, 0.62, -1.08);
    nightLights.traffic.position.set( 1.18, 1.24, 2.62);
    var nlKeys = Object.keys(nightLights);
    for (var nk = 0; nk < nlKeys.length; nk++) dioramaPivot.add(nightLights[nlKeys[nk]]);

    streetPools = [
      { mesh: createGlowDecal(0xff9a3d, 3.0), pos: [-0.10, -0.030,  1.65], maxOp: 0.42 },
      { mesh: createGlowDecal(0xffe09e, 2.4), pos: [-2.15, -0.030,  1.60], maxOp: 0.28 },
      { mesh: createGlowDecal(0xffde9c, 2.2), pos: [-3.20, -0.030,  2.35], maxOp: 0.26 },
      { mesh: createGlowDecal(0xffde9c, 2.2), pos: [ 2.40, -0.030,  0.20], maxOp: 0.26 },
      { mesh: createGlowDecal(0x28ff96, 1.5), pos: [ 1.15, -0.030,  2.25], maxOp: 0.24 },
    ];
    for (var si = 0; si < streetPools.length; si++) {
      var sp = streetPools[si];
      sp.mesh.position.set(sp.pos[0], sp.pos[1], sp.pos[2]);
      dioramaPivot.add(sp.mesh);
    }

    contactShadow = createSoftShadowPlane();
    scene.add(contactShadow);

    // Rain particles
    var rainPositions = new Float32Array(RAIN_COUNT * 2 * 3);
    rainSeeds = [];
    for (var ri = 0; ri < RAIN_COUNT; ri++) {
      rainSeeds.push({
        x: (Math.random() - 0.5) * 7.8,
        y: Math.random() * 5.6 + 0.12,
        z: (Math.random() - 0.5) * 7.8,
        speed: 7.4 + Math.random() * 4.2,
        len: 0.18 + Math.random() * 0.22,
      });
    }
    rainGeo = new THREE.BufferGeometry();
    rainGeo.setAttribute('position', new THREE.BufferAttribute(rainPositions, 3));
    rainMat = new THREE.LineBasicMaterial({ color: 0xb8d4ff, transparent: true, opacity: 0.0, depthWrite: false });
    dioramaPivot.add(new THREE.LineSegments(rainGeo, rainMat));

    // Puddle ripples
    ripplePool = [];
    var rippleGeo = new THREE.RingGeometry(0.068, 0.079, 20);
    rippleGeo.rotateX(-Math.PI / 2);
    for (var pi = 0; pi < RIPPLE_COUNT; pi++) {
      var rmat = new THREE.MeshBasicMaterial({
        color: 0xcfe2ff,
        transparent: true,
        opacity: 0.0,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      });
      var rmesh = new THREE.Mesh(rippleGeo, rmat);
      var onRoadA = Math.random() < 0.58;
      var rx = onRoadA ? (-3.5 + Math.random() * 6.0) : (1.42 + Math.random() * 1.36);
      var rz = onRoadA ? (1.28 + Math.random() * 1.38) : (-3.4 + Math.random() * 6.8);
      rmesh.position.set(rx, -0.028, rz);
      dioramaPivot.add(rmesh);
      ripplePool.push({ mesh: rmesh, phase: Math.random(), speed: 0.85 + Math.random() * 0.65 });
    }

    // Snow particles
    var snowPositions = new Float32Array(SNOW_COUNT * 3);
    snowSeeds = [];
    for (var sni = 0; sni < SNOW_COUNT; sni++) {
      var sx = (Math.random() - 0.5) * 8.4;
      var sy = Math.random() * 6.2 + 0.05;
      var sz = (Math.random() - 0.5) * 8.4;
      snowPositions[sni * 3] = sx;
      snowPositions[sni * 3 + 1] = sy;
      snowPositions[sni * 3 + 2] = sz;
      snowSeeds.push({
        baseX: sx,
        y: sy,
        baseZ: sz,
        speed: 0.65 + Math.random() * 0.65,
        swayAmp: 0.18 + Math.random() * 0.25,
        phase: Math.random() * Math.PI * 2,
      });
    }
    snowGeo = new THREE.BufferGeometry();
    snowGeo.setAttribute('position', new THREE.BufferAttribute(snowPositions, 3));
    snowMat = new THREE.PointsMaterial({
      map: createSnowflakeTexture(),
      color: 0xf4f9ff,
      size: 0.18,
      transparent: true,
      opacity: 0.0,
      depthWrite: false,
    });
    dioramaPivot.add(new THREE.Points(snowGeo, snowMat));

    // Double-tap / double-click camera reset
    renderer.domElement.addEventListener('dblclick', function () { resetCamera(false); });
    var lastTapTime = 0, lastTapX = 0, lastTapY = 0;
    renderer.domElement.addEventListener('pointerup', function (e) {
      if (e.pointerType !== 'touch' || !e.isPrimary) return;
      var now = performance.now();
      if (now - lastTapTime < 280 && Math.hypot(e.clientX - lastTapX, e.clientY - lastTapY) < 28) {
        resetCamera(false);
        lastTapTime = 0;
      } else {
        lastTapTime = now;
        lastTapX = e.clientX;
        lastTapY = e.clientY;
      }
    });

    // WebGL context loss / restore per Android stability spec
    renderer.domElement.addEventListener('webglcontextlost', function (e) {
      e.preventDefault();
      stopRenderLoop();
      state.contextLostCount += 1;
      if (state.contextLostCount > 2) {
        showWebGLFallback('图形上下文多次中断，已切换为天气预报视图');
      } else {
        showToast('画面渲染已暂停，正在恢复…', 3200);
      }
    });
    renderer.domElement.addEventListener('webglcontextrestored', function () {
      fallbackEl.hidden = true;
      updateAtmosphere(state.timeVal);
      startRenderLoop();
    });

    state.webglReady = true;
    fallbackEl.hidden = true;
    return true;
  }

  function showWebGLFallback(noteText) {
    state.webglReady = false;
    var noteEl = document.getElementById('fallback-note');
    if (noteEl && noteText) noteEl.textContent = noteText;
    fallbackEl.hidden = false;
    loaderEl.classList.add('hidden');
    updateAtmosphere(state.timeVal);
  }

  function updateWebGLSky(topHex, midHex, botHex) {
    if (!skyCtx || !skyTex) return;
    var grad = skyCtx.createLinearGradient(0, 0, 0, 256);
    grad.addColorStop(0.00, topHex);
    grad.addColorStop(0.54, midHex);
    grad.addColorStop(1.00, botHex);
    skyCtx.fillStyle = grad;
    skyCtx.fillRect(0, 0, 4, 256);
    skyTex.needsUpdate = true;
  }

  // -------------------------------------------------------------------------
  // 7. Compact Planar-Delta Mesh Decoder + Classic Script Lazy City Loader
  // -------------------------------------------------------------------------
  var pendingCityResolvers = {};
  var rawModelPayloadCache = {};
  window.__registerCityModel = function (slug, data) {
    rawModelPayloadCache[slug] = data;
    var list = pendingCityResolvers[slug];
    if (list) {
      delete pendingCityResolvers[slug];
      for (var i = 0; i < list.length; i++) list[i].resolve(data);
    }
  };

  function loadCityPayloadScript(slug) {
    if (rawModelPayloadCache[slug]) {
      return Promise.resolve(rawModelPayloadCache[slug]);
    }
    return new Promise(function (resolve, reject) {
      if (!pendingCityResolvers[slug]) {
        pendingCityResolvers[slug] = [{ resolve: resolve, reject: reject }];
        var s = document.createElement('script');
        s.src = './assets/cities/' + slug + '.js';
        s.async = true;
        s.onload = function () {
          if (s.parentNode) s.parentNode.removeChild(s);
          if (!rawModelPayloadCache[slug] && pendingCityResolvers[slug]) {
            var waiters = pendingCityResolvers[slug];
            delete pendingCityResolvers[slug];
            for (var j = 0; j < waiters.length; j++) waiters[j].reject(new Error('City payload missing'));
          }
        };
        s.onerror = function () {
          if (s.parentNode) s.parentNode.removeChild(s);
          var waiters = pendingCityResolvers[slug];
          if (waiters) {
            delete pendingCityResolvers[slug];
            for (var j = 0; j < waiters.length; j++) waiters[j].reject(new Error('Script load failed'));
          }
        };
        document.body.appendChild(s);
      } else {
        pendingCityResolvers[slug].push({ resolve: resolve, reject: reject });
      }
    });
  }

  function decodeBase64Bytes(b64) {
    var bin = atob(b64);
    var len = bin.length;
    var out = new Uint8Array(len);
    for (var i = 0; i < len; i++) out[i] = bin.charCodeAt(i);
    return out;
  }

  function decodeBytePlanarZigZag(bytes) {
    var n = bytes.length >>> 1;
    var out = new Int32Array(n);
    for (var i = 0; i < n; i++) {
      var zz = bytes[i] | (bytes[n + i] << 8);
      out[i] = (zz >>> 1) ^ -(zz & 1);
    }
    return out;
  }

  function decodePrimitiveGeometry(pr, isSmooth) {
    var box = pr[1];
    var pBytes = decodeBase64Bytes(pr[2]);
    var pDeltas = decodeBytePlanarZigZag(pBytes);
    var nv = pDeltas.length / 3;
    var pos = new Float32Array(nv * 3);
    var minX = box[0], minY = box[1], minZ = box[2];
    var sx = box[3] / 4095.0, sy = box[4] / 4095.0, sz = box[5] / 4095.0;
    var qx = 0, qy = 0, qz = 0;
    for (var vi = 0; vi < nv; vi++) {
      qx += pDeltas[vi];
      qy += pDeltas[nv + vi];
      qz += pDeltas[2 * nv + vi];
      pos[vi * 3]     = minX + qx * sx;
      pos[vi * 3 + 1] = minY + qy * sy;
      pos[vi * 3 + 2] = minZ + qz * sz;
    }

    var iBytes = decodeBase64Bytes(pr[3]);
    var iDeltas = decodeBytePlanarZigZag(iBytes);
    var ni = iDeltas.length;
    var idx = new Uint16Array(ni);
    var acc = 0;
    for (var ii = 0; ii < ni; ii++) {
      acc += iDeltas[ii];
      idx[ii] = acc;
    }

    var geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.setIndex(new THREE.BufferAttribute(idx, 1));

    if (pr[4]) {
      var uBytes = decodeBase64Bytes(pr[4]);
      var uDeltas = decodeBytePlanarZigZag(uBytes);
      var uv = new Float32Array(nv * 2);
      var qu = 0, qv = 0;
      for (var ui = 0; ui < nv; ui++) {
        qu += uDeltas[ui];
        qv += uDeltas[nv + ui];
        uv[ui * 2]     = qu / 2048.0;
        uv[ui * 2 + 1] = qv / 2048.0;
      }
      geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    }

    if (isSmooth) {
      geo.computeVertexNormals();
    }
    return geo;
  }

  function loadLocalWebpTexture(fname) {
    var tex = new THREE.Texture();
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.flipY = false;
    tex.wrapS = THREE.ClampToEdgeWrapping;
    tex.wrapT = THREE.ClampToEdgeWrapping;
    tex.minFilter = THREE.LinearMipmapLinearFilter;
    tex.magFilter = THREE.LinearFilter;
    var img = new Image();
    img.onload = function () {
      tex.image = img;
      tex.needsUpdate = true;
    };
    img.src = './assets/tex/' + fname;
    return tex;
  }

  function buildSceneFromPayload(payload) {
    var root = new THREE.Group();
    var matList = [];
    var smoothFlags = [];
    for (var mi = 0; mi < payload.m.length; mi++) {
      var md = payload.m[mi];
      // [name, colorHex, rough, metal, emHex, emInt, opacity, ds, btex, etex, smooth]
      var isSmooth = md[10] === 1;
      smoothFlags.push(isSmooth);
      var opts = {
        name: md[0],
        color: md[1],
        roughness: md[2],
        metalness: md[3],
        emissive: md[4],
        emissiveIntensity: md[5],
        flatShading: !isSmooth,
        side: md[7] ? THREE.DoubleSide : THREE.FrontSide,
      };
      if (md[6] < 0.995) {
        opts.transparent = true;
        opts.opacity = md[6];
      }
      if (md[8]) {
        opts.map = loadLocalWebpTexture(md[8]);
      }
      if (md[9]) {
        opts.emissiveMap = md[9] === md[8] && opts.map ? opts.map : loadLocalWebpTexture(md[9]);
      }
      matList.push(new THREE.MeshStandardMaterial(opts));
    }

    for (var si = 0; si < payload.st.length; si++) {
      var pr = payload.st[si];
      var mIdx = pr[0];
      var geo = decodePrimitiveGeometry(pr, smoothFlags[mIdx]);
      var mesh = new THREE.Mesh(geo, matList[mIdx]);
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      root.add(mesh);
    }

    function buildAnimNode(an) {
      var grp = new THREE.Group();
      grp.name = an.n || '';
      if (an.t) grp.position.set(an.t[0], an.t[1], an.t[2]);
      if (an.r) grp.quaternion.set(an.r[0], an.r[1], an.r[2], an.r[3]);
      if (an.s) grp.scale.set(an.s[0], an.s[1], an.s[2]);
      if (an.pr) {
        for (var pi = 0; pi < an.pr.length; pi++) {
          var p = an.pr[pi];
          var pmIdx = p[0];
          var pGeo = decodePrimitiveGeometry(p, smoothFlags[pmIdx]);
          var pMesh = new THREE.Mesh(pGeo, matList[pmIdx]);
          pMesh.castShadow = true;
          pMesh.receiveShadow = true;
          grp.add(pMesh);
        }
      }
      if (an.ch) {
        for (var ci2 = 0; ci2 < an.ch.length; ci2++) {
          grp.add(buildAnimNode(an.ch[ci2]));
        }
      }
      if (an.pm) {
        var wrap = new THREE.Group();
        var m4 = new THREE.Matrix4();
        m4.fromArray(an.pm);
        wrap.applyMatrix4(m4);
        wrap.add(grp);
        return wrap;
      }
      return grp;
    }

    for (var ai = 0; ai < payload.an.length; ai++) {
      root.add(buildAnimNode(payload.an[ai]));
    }
    return root;
  }

  // -------------------------------------------------------------------------
  // 8. Emissive Contract, Scene Binding & LRU GPU Cache
  // -------------------------------------------------------------------------
  var EMISSIVE_CONFIG = {
    Mat_Window_Lit_Warm: { day: 0.04, night: 1.95, color: 0xffd260 },
    Mat_Window_Lit_Soft: { day: 0.03, night: 1.65, color: 0xffe08a },
    Mat_Konbini_Glass:   { day: 0.06, night: 1.55, color: 0xffe49e },
    Mat_Ramen_Shoji:     { day: 0.10, night: 2.25, color: 0xffaa38 },
    Mat_Manchu_Blue:     { day: 0.06, night: 1.95, color: 0x33aaff },
    Mat_Manchu_Gold:     { day: 0.08, night: 2.10, color: 0xffc83d },
    Mat_Manchu_Ruby:     { day: 0.06, night: 2.00, color: 0xff4560 },
    Mat_Manchu_Jade:     { day: 0.06, night: 1.95, color: 0x2ee0a0 },
    Mat_Lantern_Red:     { day: 0.18, night: 2.95, color: 0xff4420 },
    Mat_PA_Sign:         { day: 0.14, night: 2.05, color: null },
    Mat_Qilou_Sign:      { day: 0.14, night: 2.15, color: null },
    Mat_Metro_Logo:      { day: 0.12, night: 2.00, color: null },
    Mat_Transit_Map:     { day: 0.10, night: 1.85, color: null },
    Mat_Neon_Purple:     { day: 0.18, night: 2.55, color: null },
    Mat_Neon_Yellow:     { day: 0.18, night: 2.40, color: null },
    Mat_Neon_Cyan:       { day: 0.18, night: 2.65, color: null },
    Mat_Neon_Pink:       { day: 0.18, night: 2.75, color: null },
    Mat_CBD_LED_Cyan:    { day: 0.02, night: 2.95, color: 0x2bd6ff, lightShow: 0 },
    Mat_CBD_LED_Gold:    { day: 0.02, night: 2.85, color: 0xffc83d, lightShow: 1 },
    Mat_CBD_LED_Magenta: { day: 0.02, night: 3.00, color: 0xff3b9c, lightShow: 2 },
    Mat_Bamboo_Crown:    { day: 0.05, night: 2.85, color: 0x5cd6ff, lightShow: 3 },
    Mat_Vending_Display: { day: 0.08, night: 1.50, color: null },
    Mat_Lamp_Glow:       { day: 0.18, night: 3.50, color: 0xffebb8 },
    Mat_Car_Headlight:   { day: 0.12, night: 3.20, color: 0xfff0ba },
    Mat_Car_Taillight:   { day: 0.08, night: 2.70, color: 0xff2020 },
    Mat_Train_Window:    { day: 0.02, night: 1.95, color: 0xffe49e },
    Mat_Taxi_Sign_Green: { day: 0.55, night: 2.45, color: 0x24ff92 },
    Mat_NB_Clock_Face:   { day: 0.15, night: 1.95, color: null },
    Mat_ZZ_Erqi_RedStar: { day: 0.35, night: 2.95, color: 0xff2b2b },
    Mat_QD_MayWind_Glow: { day: 0.15, night: 2.35, color: 0xff3b2f },
  };
  var EMISSIVE_KEYS = Object.keys(EMISSIVE_CONFIG);

  var cityCache = new Map();
  var MAX_CACHED_CITIES = window.innerWidth < 768 ? 3 : 4;
  var activeCityRoot = null;
  var activeAnim = null;

  function disposeSceneObject(obj) {
    var disposedMats = new Set();
    var disposedTex = new Set();
    obj.traverse(function (child) {
      if (child.isMesh) {
        if (child.geometry) child.geometry.dispose();
        var mats = Array.isArray(child.material) ? child.material : (child.material ? [child.material] : []);
        for (var i = 0; i < mats.length; i++) {
          var mat = mats[i];
          if (disposedMats.has(mat)) continue;
          disposedMats.add(mat);
          var tKeys = ['map', 'emissiveMap'];
          for (var k = 0; k < tKeys.length; k++) {
            var tex = mat[tKeys[k]];
            if (tex && !disposedTex.has(tex)) {
              disposedTex.add(tex);
              tex.dispose();
            }
          }
          mat.dispose();
        }
      }
    });
  }

  function touchCityCache(slug, entry) {
    if (cityCache.has(slug)) cityCache.delete(slug);
    cityCache.set(slug, entry);
    while (cityCache.size > MAX_CACHED_CITIES) {
      var oldestKey = cityCache.keys().next().value;
      var evicted = cityCache.get(oldestKey);
      if (oldestKey === state.citySlug || (evicted && evicted.root === activeCityRoot)) break;
      cityCache.delete(oldestKey);
      if (evicted) {
        if (evicted.root.parent) evicted.root.parent.remove(evicted.root);
        disposeSceneObject(evicted.root);
      }
    }
  }

  function addHeadlightBeams(vehicle, offsetX, yHeight, spreadZ, length, clipPlanes, animBucket) {
    var coneGeo = new THREE.ConeGeometry(0.18, length, 12, 1, true);
    coneGeo.translate(0, -length / 2, 0);
    coneGeo.rotateZ(Math.PI / 2);
    var coneMat = new THREE.MeshBasicMaterial({
      color: 0xfff0b8,
      transparent: true,
      opacity: 0.0,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      side: THREE.DoubleSide,
      clippingPlanes: clipPlanes,
    });
    var zs = [-spreadZ, spreadZ];
    for (var i = 0; i < zs.length; i++) {
      var m = new THREE.Mesh(coneGeo, coneMat);
      m.position.set(offsetX, yHeight, zs[i]);
      vehicle.add(m);
    }
    animBucket.headlightCones.push(coneMat);
  }

  function applyClippingToSubtree(obj, planes, animBucket) {
    var clonedMap = new Map();
    obj.traverse(function (child) {
      if (child.isMesh && child.material) {
        var orig = child.material;
        var mat = clonedMap.get(orig);
        if (!mat) {
          mat = orig.clone();
          mat.clippingPlanes = planes;
          mat.clipShadows = true;
          clonedMap.set(orig, mat);
          if (EMISSIVE_CONFIG[mat.name]) {
            if (!animBucket.materials[mat.name]) animBucket.materials[mat.name] = [];
            animBucket.materials[mat.name].push(mat);
          }
        }
        child.material = mat;
      }
    });
    return clonedMap;
  }

  function bindCityScene(model, city) {
    var anim = {
      train: null, taxi: null, keiVan: null,
      clouds: [], lanterns: [], pedestrians: [], headlightCones: [],
      materials: {},
      roadMat: null, roadBaseColor: new THREE.Color(),
      paGlassMat: null, paGlassDayColor: new THREE.Color(),
      bambooGlassMat: null, bambooGlassDayColor: new THREE.Color(),
      cloudMat: null, trafficGreenMat: null, trafficRedMat: null,
    };
    var seenMats = new Set();
    model.traverse(function (node) {
      if (node.isMesh) {
        var mat = node.material;
        if (mat && !seenMats.has(mat)) {
          seenMats.add(mat);
          if (mat.name === 'Mat_Road_Asphalt') { anim.roadMat = mat; anim.roadBaseColor.copy(mat.color); }
          if (mat.name === 'Mat_PA_Glass') { anim.paGlassMat = mat; anim.paGlassDayColor.copy(mat.color); }
          if (mat.name === 'Mat_Bamboo_Glass') { anim.bambooGlassMat = mat; anim.bambooGlassDayColor.copy(mat.color); }
          if (mat.name === 'Mat_Cloud') anim.cloudMat = mat;
          if (mat.name === 'Mat_Traffic_Green') anim.trafficGreenMat = mat;
          if (mat.name === 'Mat_Traffic_Red') anim.trafficRedMat = mat;
          if (EMISSIVE_CONFIG[mat.name]) {
            if (!anim.materials[mat.name]) anim.materials[mat.name] = [];
            anim.materials[mat.name].push(mat);
          }
        }
      }
      if (node.name === 'Anim_Train') anim.train = node;
      if (node.name === 'Anim_Car_Taxi') anim.taxi = node;
      if (node.name === 'Anim_Car_KeiVan') anim.keiVan = node;
      if (/^Anim_Cloud_\d+$/.test(node.name)) {
        anim.clouds.push({ node: node, basePos: node.position.clone(), phase: anim.clouds.length * 2.4 });
      }
      if (/^Anim_Lantern_\d+$/.test(node.name)) {
        anim.lanterns.push({ node: node, phase: anim.lanterns.length * 1.45 });
      }
      if (/^Anim_Pedestrian_\d+$/.test(node.name)) {
        var umbrella = null;
        node.traverse(function (c) {
          if (c.name && c.name.slice(-9) === '_Umbrella') umbrella = c;
        });
        anim.pedestrians.push({
          node: node,
          umbrella: umbrella,
          idx: parseInt(node.name.split('_').pop(), 10) || 0,
        });
      }
    });

    if (anim.train) {
      applyClippingToSubtree(anim.train, viaductClipPlanes, anim);
      addHeadlightBeams(anim.train, 2.52, 0.18, 0.15, 0.85, viaductClipPlanes, anim);
    }
    if (anim.taxi) {
      applyClippingToSubtree(anim.taxi, roadClipPlanes, anim);
      addHeadlightBeams(anim.taxi, 0.40, 0.15, 0.125, 0.75, roadClipPlanes, anim);
    }
    if (anim.keiVan) {
      applyClippingToSubtree(anim.keiVan, roadClipPlanes, anim);
      addHeadlightBeams(anim.keiVan, 0.38, 0.15, 0.125, 0.72, roadClipPlanes, anim);
    }

    var cityPedPaths = city.pedPaths.map(function (pp) {
      return {
        a: new THREE.Vector3(pp.a[0], pp.a[1], pp.a[2]),
        b: new THREE.Vector3(pp.b[0], pp.b[1], pp.b[2]),
        speed: pp.speed,
      };
    });
    for (var pi = 0; pi < anim.pedestrians.length; pi++) {
      var p = anim.pedestrians[pi];
      p.path = cityPedPaths[p.idx % cityPedPaths.length];
      p.t = (p.idx * 0.27) % 1.0;
      p.dir = p.idx % 2 === 0 ? 1 : -1;
    }
    for (var cl = 0; cl < anim.clouds.length; cl++) {
      anim.clouds[cl].node.traverse(function (m) { if (m.isMesh) m.castShadow = false; });
    }
    return anim;
  }

  // -------------------------------------------------------------------------
  // 9. Atmosphere & Sky Engine
  // -------------------------------------------------------------------------
  var TIME_KEYFRAMES = [
    { t: 0.00, skyTop: '#9dbce6', skyMid: '#ebcfcb', skyBot: '#f7ddc4', sunCol: '#ffcb94', sunInt: 2.15, hemiSky: '#c4d6f2', hemiGnd: '#806a60', hemiInt: 0.62, cloud: '#ffe6d8', night: 0.20 },
    { t: 0.16, skyTop: '#7eb6e8', skyMid: '#cae2f6', skyBot: '#edf0ea', sunCol: '#fff7e8', sunInt: 2.95, hemiSky: '#dceeff', hemiGnd: '#8c8076', hemiInt: 0.74, cloud: '#faf8f5', night: 0.00 },
    { t: 0.396,skyTop: '#88bbe8', skyMid: '#d4e6f5', skyBot: '#efeae0', sunCol: '#fff4e0', sunInt: 3.05, hemiSky: '#dceaff', hemiGnd: '#8c8076', hemiInt: 0.72, cloud: '#faf8f5', night: 0.00 },
    { t: 0.479,skyTop: '#7e6ca8', skyMid: '#e3968c', skyBot: '#fcc08e', sunCol: '#ff8a33', sunInt: 3.10, hemiSky: '#6b5591', hemiGnd: '#3a2c4a', hemiInt: 0.44, cloud: '#ffcba8', night: 0.42 },
    { t: 0.56, skyTop: '#242654', skyMid: '#373166', skyBot: '#463b73', sunCol: '#6984e8', sunInt: 0.24, hemiSky: '#263063', hemiGnd: '#0d1024', hemiInt: 0.20, cloud: '#343c6e', night: 0.92 },
    { t: 0.64, skyTop: '#161b42', skyMid: '#1f2554', skyBot: '#292f63', sunCol: '#6482eb', sunInt: 0.22, hemiSky: '#222d5e', hemiGnd: '#0a0d1c', hemiInt: 0.16, cloud: '#2a3363', night: 1.00 },
    { t: 0.78, skyTop: '#121638', skyMid: '#1a1f47', skyBot: '#222854', sunCol: '#5c78db', sunInt: 0.20, hemiSky: '#1e2754', hemiGnd: '#090b17', hemiInt: 0.15, cloud: '#262e59', night: 1.00 },
    { t: 0.91, skyTop: '#4a4378', skyMid: '#806696', skyBot: '#c293ad', sunCol: '#9f9be0', sunInt: 0.55, hemiSky: '#686299', hemiGnd: '#2d263d', hemiInt: 0.38, cloud: '#5d608f', night: 0.65 },
    { t: 1.00, skyTop: '#9dbce6', skyMid: '#ebcfcb', skyBot: '#f7ddc4', sunCol: '#ffcb94', sunInt: 2.15, hemiSky: '#c4d6f2', hemiGnd: '#806a60', hemiInt: 0.62, cloud: '#ffe6d8', night: 0.20 },
  ];

  var cA = new THREE.Color(), cB = new THREE.Color(), cOut = new THREE.Color();
  var nightRoadCol = new THREE.Color('#131824');
  var frostRoadCol = new THREE.Color('#7f8fa3');
  var nightGlassCol = new THREE.Color('#0c182e');

  function lerpHex(h1, h2, f) {
    cA.set(h1);
    cB.set(h2);
    cOut.copy(cA).lerp(cB, f);
    return '#' + cOut.getHexString();
  }

  function mixHex(h, targetHex, amt) {
    return lerpHex(h, targetHex, THREE.MathUtils.clamp(amt, 0, 1));
  }

  function updateSunOrb(t) {
    var c = THREE.MathUtils.clamp(t, 0, 1);
    var leftPct = 3 + c * 94;
    // Simple smooth sine wave matching the decorative SVG arc
    var yPct = 82 - Math.sin(c * Math.PI * 2) * 34;
    if (c > 0.5) yPct = 82 - Math.sin((c - 0.5) * Math.PI) * 28;
    arcOrbEl.style.left = leftPct.toFixed(1) + '%';
    arcOrbEl.style.top = Math.max(14, Math.min(86, yPct)).toFixed(1) + '%';
    arcOrbEl.classList.toggle('moon', state.nightFactor > 0.55);
  }

  function updateAtmosphere(t) {
    t = THREE.MathUtils.clamp(t, 0, 1);
    var k0 = TIME_KEYFRAMES[0];
    var k1 = TIME_KEYFRAMES[TIME_KEYFRAMES.length - 1];
    for (var i = 0; i < TIME_KEYFRAMES.length - 1; i++) {
      if (t >= TIME_KEYFRAMES[i].t && t <= TIME_KEYFRAMES[i + 1].t) {
        k0 = TIME_KEYFRAMES[i];
        k1 = TIME_KEYFRAMES[i + 1];
        break;
      }
    }
    var span = Math.max(1e-5, k1.t - k0.t);
    var f = THREE.MathUtils.smoothstep((t - k0.t) / span, 0, 1);
    var night = THREE.MathUtils.lerp(k0.night, k1.night, f);
    state.nightFactor = night;

    var sample = getCitySample(state.citySlug, state.selectedDate, t);
    var wm = sample.mode;
    var activeLabel = sample.label;
    var ccVal = sample.cloudCover;

    var rain = wm === 'rain' ? 0.85 : (wm === 'storm' ? 1.0 : 0.0);
    var storm = wm === 'storm' ? 1.0 : 0.0;
    var snow = wm === 'snow' ? 1.0 : 0.0;
    var fog = wm === 'fog' ? 1.0 : (wm === 'storm' ? 0.25 : 0.0);
    var cloudy = (wm === 'cloudy' || wm === 'rain' || wm === 'storm')
      ? (wm === 'storm' ? 0.95 : Math.max(0.45, ccVal / 100))
      : (ccVal > 40 ? (ccVal - 40) / 140 : 0.0);

    if (storm < 0.5 && state.lightningFlash > 0) {
      state.lightningFlash = 0;
      if (lightningLight) lightningLight.intensity = 0;
    }

    state.rainAmount = rain;
    state.stormAmount = storm;
    state.snowAmount = snow;
    state.fogAmount = fog;
    state.cloudyAmount = cloudy;

    var skyTop = lerpHex(k0.skyTop, k1.skyTop, f);
    var skyMid = lerpHex(k0.skyMid, k1.skyMid, f);
    var skyBot = lerpHex(k0.skyBot, k1.skyBot, f);

    if (cloudy > 0) {
      skyTop = mixHex(skyTop, night > 0.5 ? '#121833' : '#73859c', cloudy * 0.60);
      skyMid = mixHex(skyMid, night > 0.5 ? '#1b2242' : '#aab8c7', cloudy * 0.56);
      skyBot = mixHex(skyBot, night > 0.5 ? '#262e52' : '#cfd6de', cloudy * 0.52);
    }
    if (fog > 0) {
      var fogCol = night > 0.5 ? '#2b3454' : '#dce3eb';
      skyTop = mixHex(skyTop, fogCol, fog * 0.68);
      skyMid = mixHex(skyMid, fogCol, fog * 0.78);
      skyBot = mixHex(skyBot, fogCol, fog * 0.85);
    }
    if (snow > 0) {
      skyTop = mixHex(skyTop, night > 0.5 ? '#1c2a4a' : '#9ab4cf', 0.58);
      skyMid = mixHex(skyMid, night > 0.5 ? '#29395e' : '#d6e3f0', 0.62);
      skyBot = mixHex(skyBot, night > 0.5 ? '#364970' : '#eef4fa', 0.68);
    }
    if (state.lightningFlash > 0.02) {
      skyTop = mixHex(skyTop, '#dceaff', state.lightningFlash * 0.75);
      skyMid = mixHex(skyMid, '#eef5ff', state.lightningFlash * 0.65);
    }

    document.body.classList.toggle('night-ui', night > 0.54 || (storm > 0.5 && night > 0.36));

    if (state.webglReady) {
      updateWebGLSky(skyTop, skyMid, skyBot);
      sceneFog.color.set(skyBot);
      sceneFog.density = fog * 0.026 + snow * 0.008 + storm * 0.006;

      var sunDim = 1.0 - cloudy * 0.34 - fog * 0.42 - storm * 0.24 - snow * 0.22;
      sunLight.color.set(lerpHex(k0.sunCol, k1.sunCol, f));
      sunLight.intensity = Math.max(0.16, THREE.MathUtils.lerp(k0.sunInt, k1.sunInt, f) * Math.max(0.30, sunDim));

      var daylightPhase = Math.sin(THREE.MathUtils.clamp(t / 0.52, 0, 1) * Math.PI);
      var sunElev = THREE.MathUtils.lerp(3.8, 14.5, Math.pow(daylightPhase, 0.75));
      var sunX = THREE.MathUtils.lerp(-13.5, -8.5, daylightPhase);
      var sunZ = THREE.MathUtils.lerp(8.5, 4.8, daylightPhase);
      sunLight.position.set(sunX, night > 0.7 ? 12.0 : sunElev, sunZ);

      hemiLight.color.set(lerpHex(k0.hemiSky, k1.hemiSky, f));
      hemiLight.groundColor.set(lerpHex(k0.hemiGnd, k1.hemiGnd, f));
      hemiLight.intensity = THREE.MathUtils.lerp(k0.hemiInt, k1.hemiInt, f) * (1.0 + fog * 0.22 + snow * 0.18 - storm * 0.18);
      fillLight.intensity = THREE.MathUtils.lerp(0.48, 0.08, night);
      scene.environmentIntensity = THREE.MathUtils.lerp(0.52, 0.14 + rain * 0.08, night);
      renderer.toneMappingExposure = THREE.MathUtils.lerp(1.04, 1.00, night);

      var city = CITIES[state.citySlug];
      nightLights.cbdMain.color.setHex(city.accent);
      nightLights.neonSide.color.setHex(city.side);
      nightLights.shelter.position.set(city.shelterLightPos[0], city.shelterLightPos[1], city.shelterLightPos[2]);

      var lampBoost = Math.max(night, storm * 0.45, fog * 0.25);
      nightLights.shop.intensity     = lampBoost * 3.4;
      nightLights.neonSide.intensity = lampBoost * 2.1;
      nightLights.cbdMain.intensity  = lampBoost * 2.5;
      nightLights.podium.intensity   = lampBoost * 1.4;
      nightLights.lampL.intensity    = lampBoost * 1.9;
      nightLights.lampR.intensity    = lampBoost * 1.9;
      nightLights.shelter.intensity  = lampBoost * 1.3;
      nightLights.traffic.intensity  = 0.2 + lampBoost * 1.1;

      for (var spi = 0; spi < streetPools.length; spi++) {
        streetPools[spi].mesh.material.opacity = streetPools[spi].maxOp * lampBoost * (0.65 + rain * 0.45);
      }

      if (activeAnim) {
        var coneOp = Math.max(THREE.MathUtils.smoothstep(night, 0.55, 0.85), storm * 0.45) * 0.26;
        for (var hi = 0; hi < activeAnim.headlightCones.length; hi++) {
          activeAnim.headlightCones[hi].opacity = coneOp;
        }
        var emBlend = Math.max(night, storm * 0.42);
        for (var ek = 0; ek < EMISSIVE_KEYS.length; ek++) {
          var mName = EMISSIVE_KEYS[ek];
          var list = activeAnim.materials[mName];
          if (!list) continue;
          var cfg = EMISSIVE_CONFIG[mName];
          var inten = THREE.MathUtils.lerp(cfg.day, cfg.night, emBlend);
          for (var li = 0; li < list.length; li++) {
            list[li].emissiveIntensity = inten;
            if (cfg.color !== null) list[li].emissive.setHex(cfg.color);
          }
        }
        if (activeAnim.roadMat) {
          var wet = Math.max(rain, night * 0.62);
          activeAnim.roadMat.roughness = THREE.MathUtils.lerp(0.84, 0.14, wet);
          activeAnim.roadMat.metalness = THREE.MathUtils.lerp(0.02, 0.28, rain);
          activeAnim.roadMat.envMapIntensity = THREE.MathUtils.lerp(0.55, 2.6, rain);
          activeAnim.roadMat.color.copy(activeAnim.roadBaseColor).lerp(nightRoadCol, night * 0.62);
          if (snow > 0.1) activeAnim.roadMat.color.lerp(frostRoadCol, snow * (night > 0.5 ? 0.18 : 0.38));
        }
        if (activeAnim.paGlassMat) {
          activeAnim.paGlassMat.color.copy(activeAnim.paGlassDayColor).lerp(nightGlassCol, night * 0.72);
        }
        if (activeAnim.bambooGlassMat) {
          activeAnim.bambooGlassMat.color.copy(activeAnim.bambooGlassDayColor).lerp(nightGlassCol, night * 0.72);
        }
        if (activeAnim.cloudMat) {
          cA.set(lerpHex(k0.cloud, k1.cloud, f));
          if (cloudy > 0.1) cA.lerp(cB.set(night > 0.5 ? '#262f5c' : '#96a5b8'), cloudy * 0.55);
          if (storm > 0.1) cA.lerp(cB.set('#1f2647'), storm * 0.65);
          activeAnim.cloudMat.color.copy(cA);
        }
      }
      rainMat.opacity = rain * (storm > 0.5 ? 0.54 : 0.38);
      snowMat.opacity = snow * 0.90;
    }

    // Update Typography
    var cityObj = CITIES[state.citySlug];
    var clk = getBeijingClock();
    var dayLbl = formatDayPillLabel(state.selectedDate, clk.dateStr);
    cityNameEl.textContent = cityObj.nameCn;
    tempHeroEl.textContent = sample.temp + '°';
    tempSubEl.textContent = activeLabel + ' · 体感 ' + sample.apparent + '°';
    var precipPart = sample.precipProb >= 15 ? (' · 降水 ' + sample.precipProb + '%') : '';
    tempDetailEl.textContent = '湿度 ' + sample.humidity + '% · 风速 ' + sample.wind + 'km/h' + precipPart;
    forecastSummaryEl.textContent = dayLbl + ' · ' + sample.summary;

    var isToday = state.selectedDate === clk.dateStr;
    timeReadoutEl.textContent = (state.isLiveNow && isToday)
      ? ('现在 ' + formatTime24(t, true))
      : (dayLbl + ' ' + formatTime24(t, false));
    returnNowBtn.classList.toggle('visible', !(state.isLiveNow && isToday));
    timeSlider.value = t.toFixed(3);
    updateSunOrb(t);

    // Sync fallback view too
    fallbackCityEl.textContent = cityObj.nameCn;
    fallbackTempEl.textContent = sample.temp + '°';
    fallbackDescEl.textContent = dayLbl + ' · ' + activeLabel + ' · ' + sample.lo + '° ~ ' + sample.hi + '°';
  }

  // -------------------------------------------------------------------------
  // 10. City Switcher, Camera Reset, 14-Day Strip & Mood Bar
  // -------------------------------------------------------------------------
  var loadingToken = 0;

  function resetCamera(instant) {
    if (!state.webglReady || !camera || !controls) return;
    var hero = getHeroCamera(CITIES[state.citySlug]);
    if (instant) {
      state.camAnim = null;
      camera.position.copy(hero.pos);
      controls.target.copy(hero.target);
      controls.update();
    } else {
      var startOffset = camera.position.clone().sub(controls.target);
      var endOffset = hero.pos.clone().sub(hero.target);
      var sSph = new THREE.Spherical().setFromVector3(startOffset);
      var eSph = new THREE.Spherical().setFromVector3(endOffset);
      var dTheta = eSph.theta - sSph.theta;
      while (dTheta > Math.PI) dTheta -= Math.PI * 2;
      while (dTheta < -Math.PI) dTheta += Math.PI * 2;
      state.camAnim = {
        sSph: sSph,
        eSph: eSph,
        dTheta: dTheta,
        startTarget: controls.target.clone(),
        endTarget: hero.target.clone(),
        t: 0,
      };
    }
  }

  function renderDaysStrip() {
    daysStripEl.innerHTML = '';
    var clk = getBeijingClock();
    var cd = WEATHER_DB && WEATHER_DB.cities && WEATHER_DB.cities[state.citySlug];
    for (var i = 0; i < preloadedDays.length; i++) {
      (function (dateStr) {
        var dIdx = findDayIndexInDB(dateStr);
        var wmo = cd && dIdx >= 0 ? mapWmoToCondition(cd.dc[dIdx], 30) : { icon: '☀' };
        var lo = cd && dIdx >= 0 ? cd.dmin[dIdx] : CITIES[state.citySlug].baseTemp - 4;
        var hi = cd && dIdx >= 0 ? cd.dmax[dIdx] : CITIES[state.citySlug].baseTemp + 4;
        var btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'day-pill' + (dateStr === state.selectedDate ? ' active' : '');
        btn.setAttribute('role', 'option');
        btn.setAttribute('aria-selected', dateStr === state.selectedDate ? 'true' : 'false');
        btn.innerHTML =
          '<span class="day-label">' + formatDayPillLabel(dateStr, clk.dateStr) + '</span>' +
          '<span class="day-icon">' + wmo.icon + '</span>' +
          '<span class="day-range">' + lo + '°/' + hi + '°</span>';
        btn.addEventListener('click', function () {
          xhsVibrateLight();
          state.selectedDate = dateStr;
          var nowClk = getBeijingClock();
          if (dateStr === nowClk.dateStr) {
            state.isLiveNow = true;
            state.timeVal = nowClk.timeVal;
          } else {
            state.isLiveNow = false;
            state.timeVal = 0.28; // ~12:45 daytime hero lighting for future day preview
          }
          state.playingDay = false;
          updatePlayBtn();
          renderDaysStrip();
          updateAtmosphere(state.timeVal);
        });
        daysStripEl.appendChild(btn);
      })(preloadedDays[i]);
    }
  }

  async function selectCity(slug, persist) {
    var city = CITIES[slug];
    if (!city) return false;
    var myToken = ++loadingToken;

    if (!state.webglReady) {
      state.citySlug = slug;
      if (persist !== false) xhsSaveCity(slug);
      renderDaysStrip();
      renderCityGrid(citySearchEl.value);
      updateAtmosphere(state.timeVal);
      return true;
    }

    var entry = cityCache.get(slug);
    if (!entry) {
      if (!state.firstLoadDone) {
        loaderRing.style.display = '';
        loaderRetry.classList.remove('visible');
        loaderCity.textContent = city.nameCn;
        loaderSub.textContent = '正在构建 3D 城市微缩实景…';
      } else {
        cityLoadingDot.classList.add('visible');
      }
      try {
        var payload = await loadCityPayloadScript(slug);
        if (myToken !== loadingToken) return false;
        var root = buildSceneFromPayload(payload);
        // Free raw JSON base64 payload right after GPU buffers are created
        delete rawModelPayloadCache[slug];
        var animBucket = bindCityScene(root, city);
        entry = { root: root, anim: animBucket };
      } catch (err) {
        if (myToken !== loadingToken) return false;
        cityLoadingDot.classList.remove('visible');
        if (!state.firstLoadDone) {
          loaderRing.style.display = 'none';
          loaderCity.textContent = '暂无法加载城市实景';
          loaderSub.textContent = '模型资源加载失败，请点击重试';
          loaderRetry.classList.add('visible');
        } else {
          showToast(city.nameCn + '加载失败，请重试');
        }
        return false;
      }
    }

    if (myToken !== loadingToken) return false;
    state.citySlug = slug;
    if (persist !== false) xhsSaveCity(slug);

    if (activeCityRoot && activeCityRoot !== entry.root) {
      dioramaPivot.remove(activeCityRoot);
    }
    activeCityRoot = entry.root;
    activeAnim = entry.anim;
    if (activeCityRoot.parent !== dioramaPivot) {
      dioramaPivot.add(activeCityRoot);
    }
    touchCityCache(slug, entry);
    cityLoadingDot.classList.remove('visible');

    resetCamera(!state.firstLoadDone);
    renderDaysStrip();
    renderCityGrid(citySearchEl.value);
    updateAtmosphere(state.timeVal);

    if (!state.firstLoadDone) {
      state.firstLoadDone = true;
      loaderEl.classList.add('hidden');
    }
    return true;
  }

  // -------------------------------------------------------------------------
  // 11. Xiaohongshu Native Locate, Postcard Export & Note Publish
  // -------------------------------------------------------------------------
  async function locateNearestCity() {
    if (state.isLocating) return;
    var mt = await getMiniToolForClient(9490, ['getLocation']);
    if (!mt) {
      showToast('请在小红书 App 内使用定位，或直接搜索切换城市');
      return;
    }
    state.isLocating = true;
    locateBtn.classList.add('locating');
    var span = sheetLocateBtn.querySelector('span');
    if (span) span.textContent = '正在定位…';
    try {
      var loc = await mt.getLocation({ type: 'gcj02' });
      if (!loc || !Number.isFinite(loc.latitude) || !Number.isFinite(loc.longitude)) {
        showToast('未获取到有效位置，请手动选择城市');
      } else {
        var best = CITY_SPECS[0];
        var bestDist = Infinity;
        for (var i = 0; i < CITY_SPECS.length; i++) {
          var d = haversineKm(loc.latitude, loc.longitude, CITY_SPECS[i].lat, CITY_SPECS[i].lon);
          if (d < bestDist) {
            bestDist = d;
            best = CITY_SPECS[i];
          }
        }
        setSheetOpen(false);
        var ok = await selectCity(best.slug, true);
        if (ok) {
          showToast(bestDist > 200 ? ('已切换至最近城市：' + best.nameCn) : ('已定位至 ' + best.nameCn));
        }
      }
    } catch (e) {
      showToast('未获得定位权限，可手动选择城市');
    } finally {
      state.isLocating = false;
      locateBtn.classList.remove('locating');
      if (span) span.textContent = '定位当前城市';
    }
  }

  function renderPostcardDataUrl() {
    var W = 900;
    var H = 1200;
    var cv = document.createElement('canvas');
    cv.width = W;
    cv.height = H;
    var ctx = cv.getContext('2d');

    var city = CITIES[state.citySlug];
    var sample = getCitySample(state.citySlug, state.selectedDate, state.timeVal);
    var activeLabel = sample.label;
    var isNight = state.nightFactor > 0.54;

    // Background fallback gradient
    var bg = ctx.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, isNight ? '#161b42' : '#7eb6e8');
    bg.addColorStop(1, isNight ? '#292f63' : '#edf0ea');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // Draw live 3D WebGL frame (cover crop into 900x1200)
    if (state.webglReady && renderer && scene && camera) {
      renderer.render(scene, camera);
      var src = renderer.domElement;
      var sw = src.width;
      var sh = src.height;
      var targetRatio = W / H;
      var srcRatio = sw / Math.max(1, sh);
      var sx = 0, sy = 0, cropW = sw, cropH = sh;
      if (srcRatio > targetRatio) {
        cropW = sh * targetRatio;
        sx = (sw - cropW) * 0.5;
      } else {
        cropH = sw / targetRatio;
        sy = (sh - cropH) * 0.5;
      }
      ctx.drawImage(src, sx, sy, cropW, cropH, 0, 0, W, H);
    }

    // Editorial top scrim & typography
    var topScrim = ctx.createLinearGradient(0, 0, 0, 320);
    topScrim.addColorStop(0, isNight ? 'rgba(10,14,34,0.62)' : 'rgba(255,255,255,0.45)');
    topScrim.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = topScrim;
    ctx.fillRect(0, 0, W, 320);

    var botScrim = ctx.createLinearGradient(0, H - 220, 0, H);
    botScrim.addColorStop(0, 'rgba(0,0,0,0)');
    botScrim.addColorStop(1, isNight ? 'rgba(10,14,34,0.72)' : 'rgba(20,30,48,0.42)');
    ctx.fillStyle = botScrim;
    ctx.fillRect(0, H - 220, W, 220);

    var ink = isNight ? '#f6faff' : '#162238';
    var inkSub = isNight ? 'rgba(232,240,255,0.82)' : 'rgba(22,34,56,0.74)';
    ctx.fillStyle = ink;
    ctx.font = '700 66px -apple-system, "PingFang SC", sans-serif';
    ctx.fillText(city.nameCn, 58, 126);

    ctx.fillStyle = inkSub;
    ctx.font = '500 28px -apple-system, "PingFang SC", sans-serif';
    ctx.fillText(city.nameEn.toUpperCase() + '  ·  ' + state.selectedDate + '  ' + formatTime24(state.timeVal, false), 60, 174);

    ctx.fillStyle = ink;
    ctx.font = '300 112px -apple-system, "Helvetica Neue", sans-serif';
    ctx.fillText(sample.temp + '°', 54, 294);

    ctx.font = '600 34px -apple-system, "PingFang SC", sans-serif';
    ctx.fillText(activeLabel + '  ' + sample.lo + '° ~ ' + sample.hi + '°', 240, 260);
    ctx.fillStyle = inkSub;
    ctx.font = '400 25px -apple-system, "PingFang SC", sans-serif';
    ctx.fillText('体感 ' + sample.apparent + '° · 湿度 ' + sample.humidity + '% · 风速 ' + sample.wind + 'km/h', 240, 300);

    // Bottom badge
    ctx.fillStyle = '#ffffff';
    ctx.font = '600 28px -apple-system, "PingFang SC", sans-serif';
    ctx.fillText('实景天气 · 22城3D微缩世界', 58, H - 64);
    ctx.fillStyle = 'rgba(255,255,255,0.78)';
    ctx.font = '400 22px -apple-system, "PingFang SC", sans-serif';
    ctx.fillText('小红书小工具', W - 196, H - 64);

    return cv.toDataURL('image/jpeg', 0.90);
  }

  function openPostcardModal() {
    xhsVibrateLight();
    var dataUrl = renderPostcardDataUrl();
    state.lastPostcardDataUrl = dataUrl;
    var city = CITIES[state.citySlug];
    postcardTitle.textContent = city.nameCn + ' · 3D 实景明信片';
    postcardImg.src = dataUrl;
    var hasXhs = !!(window.xhs && window.xhs.miniTool);
    postcardHint.textContent = hasXhs
      ? '支持保存到系统相册或直接带图发小红书笔记'
      : '当前在普通浏览器预览，可在小红书客户端内一键保存相册或发笔记';
    postcardModal.hidden = false;
  }

  async function savePostcardToAlbum() {
    if (!state.lastPostcardDataUrl) return;
    var mt = await getMiniToolForClient(9420, ['saveImageToPhotosAlbum']);
    if (!mt) {
      showToast('请在小红书 App 内保存到相册');
      return;
    }
    try {
      var filePath = state.lastPostcardDataUrl;
      if (typeof mt.writeTempFile === 'function') {
        var tmp = await mt.writeTempFile({ data: state.lastPostcardDataUrl });
        if (tmp && tmp.filePath) filePath = tmp.filePath;
      }
      await mt.saveImageToPhotosAlbum({ filePath: filePath });
      showToast('已保存到系统相册');
    } catch (e) {
      showToast('保存取消或未获得相册权限');
    }
  }

  async function publishPostcardNote() {
    if (!state.lastPostcardDataUrl) return;
    var mt = window.xhs && window.xhs.miniTool;
    if (!mt || typeof mt.postNote !== 'function') {
      showToast('请在小红书 App 内一键发笔记');
      return;
    }
    var city = CITIES[state.citySlug];
    var sample = getCitySample(state.citySlug, state.selectedDate, state.timeVal);
    var activeLabel = sample.label;
    try {
      var mediaUrl = state.lastPostcardDataUrl;
      if (typeof mt.writeTempFile === 'function') {
        var tmp = await mt.writeTempFile({ data: state.lastPostcardDataUrl });
        if (tmp && tmp.filePath) mediaUrl = tmp.filePath;
      }
      await mt.postNote({
        title: city.nameCn + '的3D实景天气也太治愈了',
        content: city.nameCn + ' ' + state.selectedDate + ' ' + activeLabel + ' ' + sample.temp + '°C，把22座中国城市做成了3D微缩天气世界！#实景天气 #3D微缩城市 #' + city.nameCn,
        pageType: 'photo_publish',
        mediaInfo: {
          image_resources: [{ url: mediaUrl }],
        },
      });
      postcardModal.hidden = true;
    } catch (e) {
      showToast('未完成笔记发布');
    }
  }

  // -------------------------------------------------------------------------
  // 12. City Picker Sheet & Controls Wiring
  // -------------------------------------------------------------------------
  function renderCityGrid(filter) {
    var raw = (filter || '').trim();
    var q = raw.toLowerCase().replace(/['`]/g, '');
    cityGridEl.innerHTML = '';
    var shown = 0;
    for (var i = 0; i < CITY_SPECS.length; i++) {
      var c = CITY_SPECS[i];
      var match = !q || c.nameCn.indexOf(raw) >= 0 || c.nameEn.toLowerCase().indexOf(q) >= 0 || c.slug.indexOf(q) >= 0;
      if (!match) continue;
      shown++;
      (function (citySpec) {
        var btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'city-item' + (citySpec.slug === state.citySlug ? ' active' : '');
        var t = getQuickCityTemp(citySpec.slug, state.selectedDate);
        btn.innerHTML = '<span>' + citySpec.nameCn + '</span><span class="city-item-temp">' + t + '°</span>';
        btn.addEventListener('click', function () {
          xhsVibrateLight();
          setSheetOpen(false);
          selectCity(citySpec.slug, true);
        });
        cityGridEl.appendChild(btn);
      })(c);
    }
    if (shown === 0) {
      cityGridEl.innerHTML = '<div class="city-empty">未找到匹配城市</div>';
    }
  }

  function setSheetOpen(open) {
    citySheetEl.classList.toggle('open', open);
    cityTriggerBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open) {
      citySearchEl.value = '';
      renderCityGrid('');
    }
  }

  var SVG_PLAY = '<svg width="9" height="10" viewBox="0 0 10 12" fill="currentColor"><polygon points="1,0.5 9.5,6 1,11.5"/></svg>';
  var SVG_PAUSE = '<svg width="9" height="10" viewBox="0 0 10 12" fill="currentColor"><rect x="1" y="1" width="3" height="10" rx="1"/><rect x="6" y="1" width="3" height="10" rx="1"/></svg>';
  function updatePlayBtn() {
    playText.textContent = state.playingDay ? '暂停' : '预览全天';
    playIcon.innerHTML = state.playingDay ? SVG_PAUSE : SVG_PLAY;
  }

  cityTriggerBtn.addEventListener('click', function (e) {
    e.stopPropagation();
    setSheetOpen(!citySheetEl.classList.contains('open'));
  });
  citySearchEl.addEventListener('input', function () {
    renderCityGrid(citySearchEl.value);
  });
  document.addEventListener('click', function (e) {
    if (citySheetEl.classList.contains('open') && !citySheetEl.contains(e.target) && !cityTriggerBtn.contains(e.target)) {
      setSheetOpen(false);
    }
  });

  locateBtn.addEventListener('click', locateNearestCity);
  sheetLocateBtn.addEventListener('click', locateNearestCity);
  postcardBtn.addEventListener('click', openPostcardModal);
  postcardClose.addEventListener('click', function () { postcardModal.hidden = true; });
  postcardModal.addEventListener('click', function (e) {
    if (e.target === postcardModal) postcardModal.hidden = true;
  });
  saveAlbumBtn.addEventListener('click', savePostcardToAlbum);
  postNoteBtn.addEventListener('click', publishPostcardNote);

  timeSlider.addEventListener('input', function (e) {
    state.isLiveNow = false;
    state.playingDay = false;
    updatePlayBtn();
    state.timeVal = parseFloat(e.target.value);
    updateAtmosphere(state.timeVal);
  });

  playBtn.addEventListener('click', function () {
    xhsVibrateLight();
    state.playingDay = !state.playingDay;
    if (state.playingDay) {
      state.playStartedLive = state.isLiveNow;
      state.playStartVal = state.timeVal;
      state.playProgress = 0;
      state.isLiveNow = false;
    }
    updatePlayBtn();
    updateAtmosphere(state.timeVal);
  });

  returnNowBtn.addEventListener('click', function () {
    xhsVibrateLight();
    var clk = getBeijingClock();
    state.selectedDate = preloadedDays.indexOf(clk.dateStr) >= 0 ? clk.dateStr : (preloadedDays[0] || clk.dateStr);
    state.isLiveNow = state.selectedDate === clk.dateStr;
    state.playingDay = false;
    state.timeVal = clk.timeVal;
    updatePlayBtn();
    renderDaysStrip();
    updateAtmosphere(state.timeVal);
  });

  loaderRetry.addEventListener('click', function () {
    selectCity(state.citySlug, false);
  });
  fallbackRetryBtn.addEventListener('click', function () {
    state.contextLostCount = 0;
    if (initWebGL()) {
      selectCity(state.citySlug, false);
      startRenderLoop();
    } else {
      showToast('当前设备仍无法创建 WebGL 画布');
    }
  });

  // -------------------------------------------------------------------------
  // 13. Vehicle Curves & Android-Safe Animation Loop
  // -------------------------------------------------------------------------
  var taxiCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-4.85, -0.04, 2.32),
    new THREE.Vector3(-1.50, -0.04, 2.32),
    new THREE.Vector3( 1.55, -0.04, 2.32),
    new THREE.Vector3( 2.28, -0.04, 2.15),
    new THREE.Vector3( 2.46, -0.04, 1.45),
    new THREE.Vector3( 2.46, -0.04, -1.50),
    new THREE.Vector3( 2.46, -0.04, -4.85),
  ]);
  var keiCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3( 1.74, -0.04, -4.85),
    new THREE.Vector3( 1.74, -0.04, -1.50),
    new THREE.Vector3( 1.74, -0.04,  1.00),
    new THREE.Vector3( 1.56, -0.04,  1.50),
    new THREE.Vector3( 0.90, -0.04,  1.62),
    new THREE.Vector3(-1.80, -0.04,  1.62),
    new THREE.Vector3(-4.85, -0.04,  1.62),
  ]);

  var clock = new THREE.Clock();
  var elapsed = 0;
  var tmpPos = new THREE.Vector3();
  var tmpTan = new THREE.Vector3();
  var lightShowCol = new THREE.Color();

  function stopRenderLoop() {
    if (rafId !== null) {
      cancelAnimationFrame(rafId);
      rafId = null;
    }
  }

  function startRenderLoop() {
    if (rafId !== null || isPageHidden || !state.webglReady) return;
    clock.getDelta(); // Reset frame delta cleanly after background pause
    rafId = requestAnimationFrame(animate);
  }

  function animate() {
    rafId = null;
    if (isPageHidden || !state.webglReady) return;
    rafId = requestAnimationFrame(animate);

    var rawDt = clock.getDelta();
    // Adaptive DPR drop if sustained low FPS on low-end Android devices
    if (rawDt > 0.055 && currentDpr > 1.0) {
      slowFrameCount++;
      if (slowFrameCount > 45) {
        currentDpr = 1.0;
        slowFrameCount = 0;
        syncCanvasSize(false);
      }
    } else if (slowFrameCount > 0) {
      slowFrameCount--;
    }

    var dt = Math.min(rawDt, 0.05);
    elapsed += dt;

    if (state.playingDay) {
      state.playProgress += dt / 18.0;
      if (state.playProgress >= 1.0) {
        state.playingDay = false;
        state.isLiveNow = state.playStartedLive;
        state.timeVal = state.playStartedLive ? getBeijingClock().timeVal : state.playStartVal;
        updatePlayBtn();
      } else {
        state.timeVal = (state.playStartVal + state.playProgress) % 1.0;
      }
      updateAtmosphere(state.timeVal);
    }

    if (state.stormAmount > 0.5) {
      if (elapsed >= state.nextLightningAt) {
        state.lightningFlash = 1.0;
        state.nextLightningAt = elapsed + 3.2 + Math.random() * 4.2;
      }
      if (state.lightningFlash > 0.01) {
        state.lightningFlash = Math.max(0, state.lightningFlash - dt * 4.8);
        lightningLight.intensity = state.lightningFlash * 5.2;
        updateAtmosphere(state.timeVal);
      } else {
        lightningLight.intensity = 0.0;
      }
    }

    if (state.camAnim) {
      state.camAnim.t = Math.min(1, state.camAnim.t + dt * 2.2);
      var e = 1 - Math.pow(1 - state.camAnim.t, 3);
      var curSph = new THREE.Spherical(
        THREE.MathUtils.lerp(state.camAnim.sSph.radius, state.camAnim.eSph.radius, e),
        THREE.MathUtils.lerp(state.camAnim.sSph.phi, state.camAnim.eSph.phi, e),
        state.camAnim.sSph.theta + state.camAnim.dTheta * e
      );
      controls.target.lerpVectors(state.camAnim.startTarget, state.camAnim.endTarget, e);
      camera.position.setFromSpherical(curSph).add(controls.target);
      if (state.camAnim.t >= 1) state.camAnim = null;
    }

    controls.update();

    var hoverY = Math.sin(elapsed * 1.15) * 0.055;
    dioramaPivot.position.y = hoverY;
    contactShadow.scale.setScalar(1.0 - hoverY * 0.28);
    contactShadow.material.opacity = (0.86 - state.nightFactor * 0.52) * (1.0 - hoverY * 0.45);

    if (activeAnim) {
      if (activeAnim.train) {
        var cycle = (elapsed * 0.095 + 0.44) % 1.32;
        activeAnim.train.position.x = cycle <= 1.0 ? THREE.MathUtils.lerp(-6.4, 7.2, cycle) : -9.0;
      }
      if (activeAnim.taxi) {
        var u1 = (elapsed * 0.062 + 0.19) % 1.0;
        taxiCurve.getPointAt(u1, tmpPos);
        taxiCurve.getTangentAt(u1, tmpTan);
        activeAnim.taxi.position.copy(tmpPos);
        activeAnim.taxi.rotation.y = Math.atan2(-tmpTan.z, tmpTan.x);
      }
      if (activeAnim.keiVan) {
        var u2 = (elapsed * 0.056 + 0.72) % 1.0;
        keiCurve.getPointAt(u2, tmpPos);
        keiCurve.getTangentAt(u2, tmpTan);
        activeAnim.keiVan.position.copy(tmpPos);
        activeAnim.keiVan.rotation.y = Math.atan2(-tmpTan.z, tmpTan.x);
      }

      if (state.nightFactor > 0.30) {
        for (var ek = 0; ek < EMISSIVE_KEYS.length; ek++) {
          var mName = EMISSIVE_KEYS[ek];
          var cfg = EMISSIVE_CONFIG[mName];
          if (cfg.lightShow === undefined) continue;
          var list = activeAnim.materials[mName];
          if (!list) continue;
          var wave = 0.80 + 0.30 * Math.sin(elapsed * 1.45 + cfg.lightShow * 1.6);
          var hueShift = (0.54 + 0.16 * Math.sin(elapsed * 0.42 + cfg.lightShow * 1.2)) % 1.0;
          lightShowCol.setHSL(hueShift, 0.90, 0.60);
          var baseEm = THREE.MathUtils.lerp(cfg.day, cfg.night, state.nightFactor);
          for (var li = 0; li < list.length; li++) {
            list[li].emissiveIntensity = baseEm * wave;
            if (cfg.lightShow < 3) {
              list[li].emissive.setHex(cfg.color).lerp(lightShowCol, 0.42 * state.nightFactor);
            }
          }
        }
        nightLights.cbdMain.intensity = state.nightFactor * (2.2 + 0.55 * Math.sin(elapsed * 1.3));
        nightLights.neonSide.intensity = state.nightFactor * (1.9 + 0.45 * Math.cos(elapsed * 1.1));
      }

      var windSpeedMult = 1.0 + state.stormAmount * 1.2 + state.rainAmount * 0.4;
      for (var ci3 = 0; ci3 < activeAnim.clouds.length; ci3++) {
        var cObj = activeAnim.clouds[ci3];
        cObj.node.position.x = cObj.basePos.x + Math.sin(elapsed * 0.30 * windSpeedMult + cObj.phase) * 0.25;
        cObj.node.position.y = cObj.basePos.y + Math.sin(elapsed * 0.82 + cObj.phase) * 0.05;
      }
      var windAmp = 0.045 + state.rainAmount * 0.055 + state.stormAmount * 0.075;
      for (var ln = 0; ln < activeAnim.lanterns.length; ln++) {
        var lObj = activeAnim.lanterns[ln];
        lObj.node.rotation.z = Math.sin(elapsed * (2.4 + state.stormAmount * 1.5) + lObj.phase) * windAmp;
        lObj.node.rotation.x = Math.cos(elapsed * 1.9 + lObj.phase) * (windAmp * 0.55);
      }

      var openUmbrella = state.rainAmount > 0.20 || state.snowAmount > 0.20;
      var targetUmbScale = openUmbrella ? 1.0 : 0.001;
      for (var pe = 0; pe < activeAnim.pedestrians.length; pe++) {
        var p = activeAnim.pedestrians[pe];
        p.t += dt * p.path.speed * 0.26 * p.dir;
        if (p.t >= 1) { p.t = 1; p.dir = -1; }
        if (p.t <= 0) { p.t = 0; p.dir = 1; }
        p.node.position.lerpVectors(p.path.a, p.path.b, p.t);
        p.node.position.y = Math.abs(Math.sin(elapsed * 6.5 + p.idx * 1.7)) * 0.022;
        var dx = (p.path.b.x - p.path.a.x) * p.dir;
        var dz = (p.path.b.z - p.path.a.z) * p.dir;
        p.node.rotation.y = Math.atan2(-dz, dx);
        if (p.umbrella) {
          var next = THREE.MathUtils.lerp(p.umbrella.scale.x, targetUmbScale, Math.min(1, dt * 7.5));
          p.umbrella.scale.setScalar(next);
        }
      }

      var isGreen = (elapsed % 14.0) < 11.0;
      if (activeAnim.trafficGreenMat) activeAnim.trafficGreenMat.emissiveIntensity = isGreen ? (1.8 + state.nightFactor * 2.2) : 0.05;
      if (activeAnim.trafficRedMat) activeAnim.trafficRedMat.emissiveIntensity = isGreen ? 0.05 : (1.8 + state.nightFactor * 2.2);
      nightLights.traffic.color.setHex(isGreen ? 0x24ff92 : 0xff2b2b);
      streetPools[4].mesh.material.color.setHex(isGreen ? 0x28ff96 : 0xff2e2e);
    }

    if (state.rainAmount > 0.01) {
      var posArr = rainGeo.attributes.position.array;
      var slant = 0.11 + state.stormAmount * 0.14;
      var speedMult = 1.0 + state.stormAmount * 0.38;
      for (var rj = 0; rj < RAIN_COUNT; rj++) {
        var rs = rainSeeds[rj];
        rs.y -= rs.speed * speedMult * dt;
        rs.x += rs.speed * slant * dt;
        if (rs.y < -0.05) {
          rs.y = 4.6 + Math.random() * 1.2;
          rs.x = (Math.random() - 0.5) * 7.8;
          rs.z = (Math.random() - 0.5) * 7.8;
        }
        var b = rj * 6;
        posArr[b]     = rs.x;
        posArr[b + 1] = rs.y;
        posArr[b + 2] = rs.z;
        posArr[b + 3] = rs.x - rs.len * slant;
        posArr[b + 4] = rs.y + rs.len;
        posArr[b + 5] = rs.z;
      }
      rainGeo.attributes.position.needsUpdate = true;
      for (var rk = 0; rk < ripplePool.length; rk++) {
        var rp = ripplePool[rk];
        rp.phase = (rp.phase + dt * rp.speed) % 1.0;
        rp.mesh.scale.setScalar(0.30 + rp.phase * 1.45);
        rp.mesh.material.opacity = (1.0 - rp.phase) * state.rainAmount * 0.36;
      }
    } else {
      for (var rm = 0; rm < ripplePool.length; rm++) ripplePool[rm].mesh.material.opacity = 0.0;
    }

    if (state.snowAmount > 0.01) {
      var sArr = snowGeo.attributes.position.array;
      for (var sn = 0; sn < SNOW_COUNT; sn++) {
        var ss = snowSeeds[sn];
        ss.y -= ss.speed * dt;
        if (ss.y < -0.08) {
          ss.y = 5.6 + Math.random() * 0.8;
          ss.baseX = (Math.random() - 0.5) * 8.4;
          ss.baseZ = (Math.random() - 0.5) * 8.4;
        }
        sArr[sn * 3]     = ss.baseX + Math.sin(elapsed * 1.2 + ss.phase) * ss.swayAmp;
        sArr[sn * 3 + 1] = ss.y;
        sArr[sn * 3 + 2] = ss.baseZ + Math.cos(elapsed * 0.95 + ss.phase) * ss.swayAmp;
      }
      snowGeo.attributes.position.needsUpdate = true;
    }

    renderer.render(scene, camera);
  }

  var lastPortrait = window.innerWidth < window.innerHeight;
  function syncCanvasSize(allowReframe) {
    if (!state.webglReady || !renderer || !camera) return;
    var w = window.innerWidth;
    var h = window.innerHeight;
    if (w <= 0 || h <= 0) return;
    if (w === lastCanvasW && h === lastCanvasH && currentDpr === lastCanvasDpr) return;
    var prevW = lastCanvasW;
    lastCanvasW = w;
    lastCanvasH = h;
    lastCanvasDpr = currentDpr;
    renderer.setPixelRatio(currentDpr);
    renderer.setSize(w, h);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    var isPortrait = w < h;
    if (allowReframe && state.firstLoadDone && (isPortrait !== lastPortrait || Math.abs(w - prevW) > 60)) {
      lastPortrait = isPortrait;
      resetCamera(true);
    }
  }

  window.addEventListener('resize', function () {
    syncCanvasSize(true);
    syncWindowInfo();
  });

  document.addEventListener('visibilitychange', function () {
    isPageHidden = document.hidden || document.visibilityState !== 'visible';
    if (isPageHidden) {
      stopRenderLoop();
    } else {
      if (state.isLiveNow && !state.playingDay) {
        var clk = getBeijingClock();
        state.timeVal = clk.timeVal;
        updateAtmosphere(state.timeVal);
      }
      startRenderLoop();
    }
  });

  // Periodic clock tick (every 60s when live)
  setInterval(function () {
    if (!isPageHidden && state.isLiveNow && !state.playingDay) {
      var clk = getBeijingClock();
      state.timeVal = clk.timeVal;
      updateAtmosphere(state.timeVal);
    }
  }, 60000);

  // -------------------------------------------------------------------------
  // 14. Bootstrap
  // -------------------------------------------------------------------------
  async function bootstrap() {
    updatePlayBtn();
    syncWindowInfo();
    renderDaysStrip();
    renderCityGrid('');

    var savedSlug = await xhsReadSavedCity();
    var initialSlug = (savedSlug && CITIES[savedSlug]) ? savedSlug : 'shenzhen';

    var okGL = initWebGL();
    if (!okGL) {
      state.citySlug = initialSlug;
      showWebGLFallback('当前设备暂不支持 WebGL，已为您展示 14 天城市天气预报');
      return;
    }

    await selectCity(initialSlug, false);
    startRenderLoop();
  }

  bootstrap();
})();
