import React, { useEffect, useState } from 'react';
import { Mic, Volume2 } from 'lucide-react';
import { Lang, translate } from '../i18n/translations';
import { api, API_BASE_URL } from '../services/api';
import { useVoice } from '../hooks/useVoice';

export const HerdPage: React.FC<{
  lang: Lang;
  pendingCount: number;
  onSyncNow: () => void;
}> = ({ lang, pendingCount, onSyncNow }) => {
  const [animals, setAnimals] = useState<any[]>([]);
  const [observations, setObservations] = useState<any[]>([]);
  const [tagId, setTagId] = useState('');
  const [species, setSpecies] = useState('cow');
  const [breed, setBreed] = useState('HF Cross');

  const refresh = async () => {
    try {
      const [a, o] = await Promise.all([api.listAnimals(), api.listObservations()]);
      setAnimals(a);
      setObservations(o);
    } catch {
      // keep existing state when offline
    }
  };

  useEffect(() => {
    refresh();
  }, []);

  const addAnimal = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!tagId.trim()) return;
    await api.createAnimal({ tag_id: tagId.trim(), species, breed, baseline_milk_l: 12 });
    setTagId('');
    refresh();
  };

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white rounded-2xl p-5 border border-slate-200 shadow-sm">
        <div>
          <h2 className="text-lg font-bold">{translate(lang, 'herdTitle')}</h2>
          <p className="text-sm text-slate-600">
            {translate(lang, 'pendingSyncCount')}: <strong>{pendingCount}</strong>
          </p>
        </div>
        {pendingCount > 0 && (
          <button
            type="button"
            onClick={onSyncNow}
            className="px-4 py-2.5 rounded-xl bg-[#2E7D32] text-white font-bold text-sm"
          >
            {translate(lang, 'syncNow')}
          </button>
        )}
      </div>

      <form
        onSubmit={addAnimal}
        className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm grid sm:grid-cols-4 gap-3 items-end"
      >
        <label className="text-sm font-semibold">
          {translate(lang, 'animalTagLabel')}
          <input
            value={tagId}
            onChange={(e) => setTagId(e.target.value)}
            placeholder="e.g. Cow-01"
            className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2"
          />
        </label>
        <label className="text-sm font-semibold">
          {translate(lang, 'speciesLabel')}
          <select
            value={species}
            onChange={(e) => setSpecies(e.target.value)}
            className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2"
          >
            <option value="cow">{translate(lang, 'speciesCow')}</option>
            <option value="buffalo">{translate(lang, 'speciesBuffalo')}</option>
            <option value="goat">{translate(lang, 'speciesGoat')}</option>
            <option value="sheep">{translate(lang, 'speciesSheep')}</option>
            <option value="poultry">{translate(lang, 'speciesPoultry')}</option>
          </select>
        </label>
        <label className="text-sm font-semibold">
          {translate(lang, 'breedLabel')}
          <input
            value={breed}
            onChange={(e) => setBreed(e.target.value)}
            className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2"
          />
        </label>
        <button
          type="submit"
          className="px-4 py-2.5 rounded-xl bg-[#2E7D32] text-white font-bold min-h-[44px]"
        >
          {translate(lang, 'registerAnimal')}
        </button>
      </form>

      <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm overflow-x-auto">
        <h3 className="font-bold mb-3">
          {translate(lang, 'registeredAnimals')} ({animals.length})
        </h3>
        <table className="w-full text-sm text-left">
          <thead className="text-xs uppercase text-slate-500 border-b">
            <tr>
              <th className="py-2 pr-3">{translate(lang, 'colTag')}</th>
              <th className="py-2 pr-3">{translate(lang, 'colSpecies')}</th>
              <th className="py-2 pr-3">{translate(lang, 'colBreed')}</th>
              <th className="py-2">{translate(lang, 'colStatus')}</th>
            </tr>
          </thead>
          <tbody>
            {animals.map((a) => (
              <tr key={a.id} className="border-b border-slate-100">
                <td className="py-2 pr-3 font-semibold">{a.tag_id}</td>
                <td className="py-2 pr-3">{a.species}</td>
                <td className="py-2 pr-3">{a.breed}</td>
                <td className="py-2">{a.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm overflow-x-auto">
        <h3 className="font-bold mb-3">
          {translate(lang, 'observationHistory')} ({observations.length})
        </h3>
        <table className="w-full text-sm text-left">
          <thead className="text-xs uppercase text-slate-500 border-b">
            <tr>
              <th className="py-2 pr-3">{translate(lang, 'colAnimal')}</th>
              <th className="py-2 pr-3">{translate(lang, 'colSpecies')}</th>
              <th className="py-2 pr-3">{translate(lang, 'colThi')}</th>
              <th className="py-2 pr-3">{translate(lang, 'colRisk')}</th>
              <th className="py-2">{translate(lang, 'colScore')}</th>
            </tr>
          </thead>
          <tbody>
            {observations.map((o) => (
              <tr key={o.id} className="border-b border-slate-100">
                <td className="py-2 pr-3 font-semibold">{o.animal_tag}</td>
                <td className="py-2 pr-3">{o.species}</td>
                <td className="py-2 pr-3">{o.thi}</td>
                <td className="py-2 pr-3 font-bold">{o.risk_level}</td>
                <td className="py-2">{o.score}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export const AiAssistantPage: React.FC<{
  lang: Lang;
  species: string;
  risk: string;
  thi: number;
}> = ({ lang, species, risk, thi }) => {
  const [question, setQuestion] = useState('');
  const [history, setHistory] = useState<{ q: string; a: string; mode: string }[]>([]);
  const { listening, voiceError, speak, startRecognition } = useVoice(lang);

  const submit = async (text?: string) => {
    const q = (text ?? question).trim() || 'What should I do now?';
    try {
      const res = await api.askAi({ question: q, species, risk_level: risk, thi, lang });
      setHistory((prev) => [{ q, a: res.answer, mode: res.mode }, ...prev]);
      setQuestion('');
    } catch {
      setHistory((prev) => [
        { q, a: translate(lang, `risk${risk}` as any), mode: 'offline_fallback' },
        ...prev,
      ]);
    }
  };

  return (
    <div className="space-y-4">
      <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-3">
        <h2 className="text-lg font-bold">{translate(lang, 'aiTitle')}</h2>
        <p className="text-xs font-semibold text-emerald-800 bg-emerald-50 p-2.5 rounded-xl">
          {translate(lang, 'aiDisclaimer')}
        </p>

        <div className="flex flex-wrap gap-2">
          <input
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder={translate(lang, 'aiPlaceholder')}
            className="flex-1 min-w-[200px] rounded-xl border border-slate-300 px-3 py-2.5"
          />
          <button
            type="button"
            onClick={() => startRecognition((txt) => setQuestion(txt))}
            className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl border border-slate-300 font-bold"
          >
            <Mic className="w-4 h-4" />
            {listening ? translate(lang, 'listening') : translate(lang, 'speakQuestion')}
          </button>
          <button
            type="button"
            onClick={() => submit()}
            className="px-5 py-2.5 rounded-xl bg-[#2E7D32] text-white font-bold"
          >
            {translate(lang, 'askBtn')}
          </button>
        </div>
        {voiceError && <p className="text-xs text-amber-700">{voiceError}</p>}
      </div>

      {history.map((item, idx) => (
        <div key={idx} className="bg-white rounded-2xl p-4 border border-slate-200 shadow-sm space-y-2">
          <div className="text-xs text-slate-500 font-semibold">Q: {item.q}</div>
          <pre className="whitespace-pre-wrap font-sans text-sm text-[#1F2933]">{item.a}</pre>
          <button
            type="button"
            onClick={() => speak(item.a)}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-emerald-50 text-[#1B5E20] text-xs font-bold"
          >
            <Volume2 className="w-4 h-4" /> {translate(lang, 'listen')}
          </button>
        </div>
      ))}
    </div>
  );
};

export const MarketplacePage: React.FC<{ lang: Lang }> = ({ lang }) => {
  const [items, setItems] = useState<any[]>([]);
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState('All');
  const [mask, setMask] = useState(true);
  const [name, setName] = useState('');
  const [contact, setContact] = useState('');

  const load = async () => {
    try {
      const params = new URLSearchParams({
        category,
        query,
        mask_contacts: String(mask),
      });
      setItems(await api.listMarketplace(params));
    } catch {
      setItems([]);
    }
  };

  useEffect(() => {
    load();
  }, [category, mask]);

  const addListing = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim() || !contact.trim()) return;
    await api.createListing({
      name: name.trim(),
      category: 'Fodder & Feed Sellers',
      location: 'Nagpur',
      distance_km: 5,
      items: ['Green fodder'],
      contact: contact.trim(),
    });
    setName('');
    setContact('');
    load();
  };

  return (
    <div className="space-y-5">
      <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-3">
        <h2 className="text-lg font-bold">{translate(lang, 'marketplaceTitle')}</h2>
        <div className="grid sm:grid-cols-4 gap-3">
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={translate(lang, 'searchPlaceholder')}
            className="rounded-xl border border-slate-300 px-3 py-2"
          />
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="rounded-xl border border-slate-300 px-3 py-2"
          >
            <option value="All">{translate(lang, 'allCategories')}</option>
            <option value="Fodder & Feed Sellers">Fodder & Feed Sellers</option>
            <option value="Cooling & Equipment Buyers/Sellers">Cooling & Equipment</option>
            <option value="Veterinary & AI Services">Veterinary & AI</option>
            <option value="Livestock Buyer/Seller Market">Livestock Market</option>
            <option value="Milk Chilling / Collection Buyers">Milk Chilling</option>
          </select>
          <label className="inline-flex items-center gap-2 text-sm font-semibold">
            <input type="checkbox" checked={mask} onChange={(e) => setMask(e.target.checked)} />
            {translate(lang, 'maskContacts')}
          </label>
          <button
            type="button"
            onClick={load}
            className="px-4 py-2 rounded-xl bg-[#2E7D32] text-white font-bold"
          >
            {translate(lang, 'filterBtn')}
          </button>
        </div>
      </div>

      <form
        onSubmit={addListing}
        className="bg-white rounded-2xl p-4 border border-slate-200 shadow-sm grid sm:grid-cols-3 gap-3"
      >
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder={translate(lang, 'providerPlaceholder')}
          className="rounded-xl border border-slate-300 px-3 py-2"
        />
        <input
          value={contact}
          onChange={(e) => setContact(e.target.value)}
          placeholder={translate(lang, 'phonePlaceholder')}
          className="rounded-xl border border-slate-300 px-3 py-2"
        />
        <button type="submit" className="px-4 py-2 rounded-xl bg-[#2E7D32] text-white font-bold">
          {translate(lang, 'createListing')}
        </button>
      </form>

      <div className="grid sm:grid-cols-2 gap-4">
        {items.map((item) => (
          <div key={item.id} className="bg-white rounded-2xl p-4 border border-slate-200 shadow-sm space-y-2">
            <div className="flex items-center justify-between gap-2">
              <div className="font-bold">{item.name}</div>
              <span
                className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                  item.is_demo ? 'bg-amber-100 text-amber-900' : 'bg-emerald-100 text-emerald-900'
                }`}
              >
                {item.is_demo ? translate(lang, 'demoBadge') : translate(lang, 'genuineBadge')}
              </span>
            </div>
            <div className="text-xs text-slate-600">
              {item.category} • {item.location} ({item.distance_km} km)
            </div>
            <div className="text-sm font-mono bg-slate-50 px-2.5 py-1.5 rounded-lg">
              {item.display_contact}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export const EvidencePage: React.FC<{ lang: Lang }> = ({ lang }) => {
  const [ev, setEv] = useState<any>(null);
  useEffect(() => {
    api.getEvidence().then(setEv).catch(() => setEv(null));
  }, []);

  return (
    <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm space-y-4">
      <h2 className="text-lg font-bold">{translate(lang, 'navEvidence')}</h2>
      <p className="text-sm">
        <strong>THI Formula:</strong>{' '}
        <code>{ev?.thi_formula || 'THI = (1.8*T + 32) - (0.55 - 0.0055*RH)*(1.8*T - 26)'}</code>
      </p>
      <div className="grid sm:grid-cols-2 gap-3 text-sm">
        {ev?.species_thresholds &&
          Object.entries(ev.species_thresholds).map(([sp, info]: [string, any]) => (
            <div key={sp} className="p-3 rounded-xl bg-slate-50 border border-slate-200">
              <div className="font-bold uppercase text-[#1B5E20]">{sp}</div>
              <div className="text-xs text-slate-600 mt-1">Cutoffs: {info.cutoffs.join(' / ')}</div>
              <div className="text-xs mt-1">{info.rationale}</div>
              <div className="text-xs text-slate-500 mt-1">{info.uncertainty}</div>
            </div>
          ))}
      </div>
    </div>
  );
};

export const EconomicsPage: React.FC<{ lang: Lang }> = ({ lang }) => {
  const [milkYield, setMilkYield] = useState(12);
  const [price, setPrice] = useState(45);
  const [dropPct, setDropPct] = useState(15);
  const [coolCost, setCoolCost] = useState(150);
  const [res, setRes] = useState<any>(null);

  const calc = async () => {
    try {
      const data = await api.computeEconomics({
        species: 'cow',
        milk_yield_l: milkYield,
        milk_price_inr: price,
        milk_drop_pct: dropPct,
        cooling_cost_inr: coolCost,
        operating_cost_inr: 30,
        thi_level: 2,
        days: 1,
      });
      setRes(data);
    } catch {
      // ignore offline
    }
  };

  useEffect(() => {
    calc();
  }, [milkYield, price, dropPct, coolCost]);

  return (
    <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm space-y-4">
      <h2 className="text-lg font-bold">{translate(lang, 'economicsTitle')}</h2>
      <div className="grid sm:grid-cols-4 gap-3">
        <label className="text-sm font-semibold">
          {translate(lang, 'yieldLabel')}
          <input type="number" value={milkYield} onChange={(e) => setMilkYield(Number(e.target.value))} className="mt-1 w-full rounded-xl border px-3 py-2" />
        </label>
        <label className="text-sm font-semibold">
          {translate(lang, 'priceLabel')}
          <input type="number" value={price} onChange={(e) => setPrice(Number(e.target.value))} className="mt-1 w-full rounded-xl border px-3 py-2" />
        </label>
        <label className="text-sm font-semibold">
          {translate(lang, 'milkDropLabel')}
          <input type="number" value={dropPct} onChange={(e) => setDropPct(Number(e.target.value))} className="mt-1 w-full rounded-xl border px-3 py-2" />
        </label>
        <label className="text-sm font-semibold">
          {translate(lang, 'coolingCostLabel')}
          <input type="number" value={coolCost} onChange={(e) => setCoolCost(Number(e.target.value))} className="mt-1 w-full rounded-xl border px-3 py-2" />
        </label>
      </div>
      {res && (
        <div className="grid sm:grid-cols-4 gap-3">
          <div className="p-3 rounded-xl bg-slate-50"><div className="text-xs">{translate(lang, 'dailyLossLabel')}</div><div className="font-extrabold text-lg">₹{res.loss.daily_milk_revenue_loss_inr}</div></div>
          <div className="p-3 rounded-xl bg-slate-50"><div className="text-xs">{translate(lang, 'monthlyLossLabel')}</div><div className="font-extrabold text-lg">₹{res.loss.projected_monthly_loss_inr}</div></div>
          <div className="p-3 rounded-xl bg-slate-50"><div className="text-xs">{translate(lang, 'netBenefitLabel')}</div><div className="font-extrabold text-lg">₹{res.roi.net_benefit_inr}</div></div>
          <div className="p-3 rounded-xl bg-slate-50"><div className="text-xs">{translate(lang, 'paybackLabel')}</div><div className="font-extrabold text-lg">{res.roi.payback_days}</div></div>
        </div>
      )}
    </div>
  );
};

export const ReportsPage: React.FC<{ lang: Lang; risk: string; thi: number }> = ({
  lang,
  risk,
  thi,
}) => {
  const [share, setShare] = useState<{ whatsapp: string; sms: string } | null>(null);
  useEffect(() => {
    api.getShareSummaries(risk, thi, lang).then(setShare).catch(() => setShare(null));
  }, [lang, risk, thi]);

  return (
    <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm space-y-4">
      <h2 className="text-lg font-bold">{translate(lang, 'reportsTitle')}</h2>
      <div className="flex flex-wrap gap-3">
        <a
          href={`${API_BASE_URL}/api/v1/reports/pdf?lang=${lang}`}
          target="_blank"
          rel="noreferrer"
          className="px-5 py-3 rounded-xl bg-[#2E7D32] text-white font-bold text-sm"
        >
          {translate(lang, 'downloadPdf')}
        </a>
        <a
          href={`${API_BASE_URL}/api/v1/reports/csv`}
          target="_blank"
          rel="noreferrer"
          className="px-5 py-3 rounded-xl border border-[#2E7D32] text-[#1B5E20] font-bold text-sm"
        >
          {translate(lang, 'downloadCsv')}
        </a>
      </div>
      {share && (
        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <div className="text-xs font-bold mb-1">{translate(lang, 'whatsappSummary')}</div>
            <pre className="p-3 rounded-xl bg-slate-50 text-xs whitespace-pre-wrap">{share.whatsapp}</pre>
          </div>
          <div>
            <div className="text-xs font-bold mb-1">{translate(lang, 'smsSummary')}</div>
            <pre className="p-3 rounded-xl bg-slate-50 text-xs whitespace-pre-wrap">{share.sms}</pre>
          </div>
        </div>
      )}
    </div>
  );
};

export const SettingsPage: React.FC<{
  lang: Lang;
  highContrast: boolean;
  setHighContrast: (v: boolean) => void;
}> = ({ lang, highContrast, setHighContrast }) => {
  const [farmName, setFarmName] = useState('');
  const [tokenMsg, setTokenMsg] = useState('');

  const registerFarm = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!farmName.trim()) return;
    const res = await api.createFarm({
      name: farmName.trim(),
      location_label: 'Nagpur',
      lat: 21.1458,
      lon: 79.0882,
    });
    localStorage.setItem('lhsa_farm_token', res.farm_token);
    setTokenMsg(`Farm connected (${res.name}).`);
    setFarmName('');
  };

  return (
    <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm space-y-4">
      <h2 className="text-lg font-bold">{translate(lang, 'settingsTitle')}</h2>
      <label className="inline-flex items-center gap-2 font-semibold text-sm">
        <input
          type="checkbox"
          checked={highContrast}
          onChange={(e) => setHighContrast(e.target.checked)}
        />
        {translate(lang, 'highContrastLabel')}
      </label>

      <form onSubmit={registerFarm} className="flex flex-wrap gap-3 pt-2">
        <input
          value={farmName}
          onChange={(e) => setFarmName(e.target.value)}
          placeholder={translate(lang, 'farmPlaceholder')}
          className="flex-1 min-w-[200px] rounded-xl border px-3 py-2"
        />
        <button type="submit" className="px-4 py-2 rounded-xl bg-[#2E7D32] text-white font-bold">
          {translate(lang, 'saveFarmBtn')}
        </button>
      </form>
      {tokenMsg && <p className="text-sm text-emerald-700 font-semibold">{tokenMsg}</p>}
    </div>
  );
};
