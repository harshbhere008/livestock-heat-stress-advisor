import React, { useEffect, useState } from 'react';
import { Layout, PageId } from './components/Layout';
import { Lang, translate } from './i18n/translations';
import { api } from './services/api';
import {
  getOfflineCache,
  getPendingObservations,
  queueOfflineObservation,
  removePendingObservation,
  setOfflineCache,
} from './services/offlineDb';
import { useVoice } from './hooks/useVoice';
import {
  AdvisoryPage,
  AdvisoryState,
  DashboardPage,
  LandingPage,
  WeatherPage,
} from './pages/PrimaryPages';
import {
  AiAssistantPage,
  EconomicsPage,
  EvidencePage,
  HerdPage,
  MarketplacePage,
  ReportsPage,
  SettingsPage,
} from './pages/SecondaryPages';

export default function App() {
  const [lang, setLangState] = useState<Lang>(() => {
    const saved = localStorage.getItem('lhsa_lang');
    return saved === 'hi' || saved === 'mr' ? saved : 'en';
  });
  const setLang = (l: Lang) => {
    localStorage.setItem('lhsa_lang', l);
    setLangState(l);
  };

  const [page, setPage] = useState<PageId>('landing');
  const [isOnline, setIsOnline] = useState<boolean>(
    typeof navigator !== 'undefined' ? navigator.onLine : true
  );
  const [highContrast, setHighContrast] = useState(false);

  const [locationName, setLocationName] = useState('Nagpur');
  const [lat, setLat] = useState(21.1458);
  const [lon, setLon] = useState(79.0882);

  const [species, setSpecies] = useState<'cow' | 'buffalo' | 'goat' | 'sheep' | 'poultry'>('cow');
  const [signs, setSigns] = useState<string[]>([]);
  const [water, setWater] = useState<'adequate' | 'limited' | 'none'>('adequate');
  const [shade, setShade] = useState<'shaded and ventilated' | 'partial' | 'none'>(
    'shaded and ventilated'
  );
  const [respRate, setRespRate] = useState(30);
  const [bodyTemp, setBodyTemp] = useState(38.5);
  const [feedDrop, setFeedDrop] = useState(0);
  const [milkDrop, setMilkDrop] = useState(0);

  const [weather, setWeather] = useState<any>(null);
  const [advisory, setAdvisory] = useState<any>(null);
  const [alerts, setAlerts] = useState<any[]>([]);
  const [pendingCount, setPendingCount] = useState(0);
  const [saveStatus, setSaveStatus] = useState<string | null>(null);

  const { speaking, speak, stopSpeaking } = useVoice(lang);

  const syncPending = async () => {
    const pending = await getPendingObservations();
    for (const item of pending) {
      try {
        await api.saveObservation(item as unknown as Record<string, unknown>);
        await removePendingObservation(item.client_sync_id);
      } catch {
        break;
      }
    }
    const remaining = await getPendingObservations();
    setPendingCount(remaining.length);
  };

  useEffect(() => {
    const onOnline = () => {
      setIsOnline(true);
      syncPending();
    };
    const onOffline = () => setIsOnline(false);
    window.addEventListener('online', onOnline);
    window.addEventListener('offline', onOffline);
    getPendingObservations().then((p) => setPendingCount(p.length));
    return () => {
      window.removeEventListener('online', onOnline);
      window.removeEventListener('offline', onOffline);
    };
  }, []);

  useEffect(() => {
    (async () => {
      try {
        const w = await api.getWeather(lat, lon, locationName, species);
        setWeather(w);
        setOfflineCache('last_weather', w);
        const al = await api.getAlerts(species);
        setAlerts(al);
      } catch {
        const cached = await getOfflineCache<any>('last_weather');
        if (cached) setWeather({ ...cached, status: 'CACHED' });
      }
    })();
  }, [lat, lon, locationName, species]);

  useEffect(() => {
    const temp_c = weather?.current?.temp_c ?? 30;
    const rh_pct = weather?.current?.rh_pct ?? 50;
    (async () => {
      try {
        const adv = await api.computeAdvisory({
          temp_c,
          rh_pct,
          species,
          resp_rate: respRate,
          body_temp_c: bodyTemp,
          feed_drop_pct: feedDrop,
          milk_drop_pct: milkDrop,
          water_access: water,
          shelter: shade,
          signs,
          lang,
        });
        setAdvisory(adv);
        setOfflineCache('last_advisory', adv);
      } catch {
        const cached = await getOfflineCache<any>('last_advisory');
        if (cached) setAdvisory(cached);
      }
    })();
  }, [weather, species, respRate, bodyTemp, feedDrop, milkDrop, water, shade, signs, lang]);

  const toggleSign = (s: string) => {
    setSigns((prev) => (prev.includes(s) ? prev.filter((x) => x !== s) : [...prev, s]));
  };

  const onSaveObservation = async () => {
    const payload = {
      client_sync_id: `sync-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
      animal_tag: `${species.toUpperCase()}-01`,
      species,
      status: 'Lactating' as const,
      signs,
      temp_c: weather?.current?.temp_c ?? 30,
      rh_pct: weather?.current?.rh_pct ?? 50,
      water_access: water,
      shelter: shade,
      resp_rate: respRate,
      body_temp_c: bodyTemp,
      feed_drop_pct: feedDrop,
      milk_drop_pct: milkDrop,
      notes: '',
      saved_at: new Date().toISOString(),
    };
    try {
      await api.saveObservation(payload);
      setSaveStatus(translate(lang, 'savedOnline'));
    } catch {
      await queueOfflineObservation(payload);
      const pending = await getPendingObservations();
      setPendingCount(pending.length);
      setSaveStatus(translate(lang, 'savedOffline'));
    }
  };

  const state: AdvisoryState = {
    species,
    setSpecies,
    signs,
    toggleSign,
    water,
    setWater,
    shade,
    setShade,
    respRate,
    setRespRate,
    bodyTemp,
    setBodyTemp,
    feedDrop,
    setFeedDrop,
    milkDrop,
    setMilkDrop,
    advisory,
    weather,
    alerts,
    onAckAlert: async (id) => {
      await api.ackAlert(id);
      setAlerts((prev) => prev.map((a) => (a.id === id ? { ...a, acknowledged: true } : a)));
    },
    onSaveObservation,
    saveStatus,
    onUseGps: () => {
      if (!navigator.geolocation) return;
      navigator.geolocation.getCurrentPosition((pos) => {
        setLocationName('GPS Farm');
        setLat(pos.coords.latitude);
        setLon(pos.coords.longitude);
      });
    },
    lat,
    lon,
    locationName,
    setLocation: (n, la, lo) => {
      setLocationName(n);
      setLat(la);
      setLon(lo);
    },
  };

  return (
    <Layout
      lang={lang}
      setLang={setLang}
      page={page}
      setPage={setPage}
      isOnline={isOnline}
      pendingCount={pendingCount}
      highContrast={highContrast}
    >
      {page === 'landing' && <LandingPage lang={lang} setPage={setPage} />}
      {page === 'dashboard' && (
        <DashboardPage
          lang={lang}
          state={state}
          speak={speak}
          speaking={speaking}
          stopSpeak={stopSpeaking}
        />
      )}
      {page === 'advisory' && <AdvisoryPage lang={lang} state={state} />}
      {page === 'weather' && <WeatherPage lang={lang} state={state} />}
      {page === 'herd' && (
        <HerdPage lang={lang} pendingCount={pendingCount} onSyncNow={syncPending} />
      )}
      {page === 'ai' && (
        <AiAssistantPage
          lang={lang}
          species={species}
          risk={advisory?.risk_level || 'GREEN'}
          thi={advisory?.thi ?? 70}
        />
      )}
      {page === 'marketplace' && <MarketplacePage lang={lang} />}
      {page === 'evidence' && <EvidencePage lang={lang} />}
      {page === 'economics' && <EconomicsPage lang={lang} />}
      {page === 'reports' && (
        <ReportsPage
          lang={lang}
          risk={advisory?.risk_level || 'GREEN'}
          thi={advisory?.thi ?? 70}
        />
      )}
      {page === 'settings' && (
        <SettingsPage
          lang={lang}
          highContrast={highContrast}
          setHighContrast={setHighContrast}
        />
      )}
    </Layout>
  );
}
