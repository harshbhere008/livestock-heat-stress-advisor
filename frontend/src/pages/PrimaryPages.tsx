import React from 'react';
import { AlertTriangle, CheckCircle2, MapPin, Phone, Volume2, VolumeX } from 'lucide-react';
import { Lang, translate } from '../i18n/translations';
import { ThiChart } from '../components/ThiChart';
import { PageId } from '../components/Layout';

export interface AdvisoryState {
  species: 'cow' | 'buffalo' | 'goat' | 'sheep' | 'poultry';
  setSpecies: (s: 'cow' | 'buffalo' | 'goat' | 'sheep' | 'poultry') => void;
  signs: string[];
  toggleSign: (s: string) => void;
  water: 'adequate' | 'limited' | 'none';
  setWater: (w: 'adequate' | 'limited' | 'none') => void;
  shade: 'shaded and ventilated' | 'partial' | 'none';
  setShade: (sh: 'shaded and ventilated' | 'partial' | 'none') => void;
  respRate: number;
  setRespRate: (n: number) => void;
  bodyTemp: number;
  setBodyTemp: (n: number) => void;
  feedDrop: number;
  setFeedDrop: (n: number) => void;
  milkDrop: number;
  setMilkDrop: (n: number) => void;
  advisory: any;
  weather: any;
  alerts: any[];
  onAckAlert: (id: number) => void;
  onSaveObservation: () => void;
  saveStatus: string | null;
  onUseGps: () => void;
  lat: number;
  lon: number;
  locationName: string;
  setLocation: (name: string, lat: number, lon: number) => void;
}

const RISK_BG: Record<string, string> = {
  GREEN: 'bg-[#43A047] text-white',
  YELLOW: 'bg-[#F9A825] text-[#1F2933]',
  ORANGE: 'bg-[#FB8C00] text-white',
  RED: 'bg-[#E53935] text-white',
};

const RISK_FACE: Record<string, string> = {
  GREEN: '😊',
  YELLOW: '🙂',
  ORANGE: '😟',
  RED: '🚨',
};

export const LandingPage: React.FC<{ lang: Lang; setPage: (p: PageId) => void }> = ({
  lang,
  setPage,
}) => (
  <div className="space-y-6">
    <section className="rounded-2xl bg-gradient-to-br from-[#1B5E20] via-[#2E7D32] to-[#43A047] text-white p-6 sm:p-10 shadow-lg">
      <div className="inline-flex gap-2 mb-3 flex-wrap">
        <span className="px-3 py-1 rounded-full bg-white/20 text-xs font-bold">PS-19</span>
        <span className="px-3 py-1 rounded-full bg-white/20 text-xs font-bold">SDG 2 • 3 • 13</span>
      </div>
      <h1 className="text-2xl sm:text-4xl font-extrabold leading-tight">
        {translate(lang, 'appTitle')}
      </h1>
      <p className="mt-3 text-emerald-50 text-base sm:text-lg max-w-2xl">
        {translate(lang, 'appTagline')}
      </p>
      <div className="mt-6 flex flex-wrap gap-3">
        <button
          type="button"
          onClick={() => setPage('dashboard')}
          className="px-6 py-3.5 rounded-xl bg-white text-[#1B5E20] font-bold shadow hover:bg-emerald-50 min-h-[48px]"
        >
          {translate(lang, 'heroCta')}
        </button>
        <button
          type="button"
          onClick={() => setPage('advisory')}
          className="px-6 py-3.5 rounded-xl bg-emerald-900/50 border border-white/30 text-white font-bold hover:bg-emerald-900/70 min-h-[48px]"
        >
          {translate(lang, 'heroSecondary')}
        </button>
      </div>
    </section>

    <div className="grid sm:grid-cols-3 gap-4">
      {[
        { icon: '🌡️', title: translate(lang, 'navWeather'), desc: 'Open-Meteo 24h & 72h THI' },
        { icon: '🐄', title: translate(lang, 'navAdvisory'), desc: 'Species-specific risk & 1962 vet link' },
        { icon: '📶', title: translate(lang, 'offlineBadge'), desc: 'PWA + IndexedDB auto-sync' },
      ].map((c) => (
        <div key={c.title} className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-sm">
          <div className="text-2xl mb-2">{c.icon}</div>
          <div className="font-bold text-base">{c.title}</div>
          <div className="text-sm text-slate-600 mt-1">{c.desc}</div>
        </div>
      ))}
    </div>
  </div>
);

export const DashboardPage: React.FC<{
  lang: Lang;
  state: AdvisoryState;
  speak: (t: string) => void;
  speaking: boolean;
  stopSpeak: () => void;
}> = ({ lang, state, speak, speaking, stopSpeak }) => {
  const risk = state.advisory?.risk_level || 'GREEN';
  const verdict = translate(lang, `risk${risk}` as any);

  return (
    <div className="space-y-5">
      {/* Verdict Card */}
      <div className={`rounded-2xl p-5 shadow-md ${RISK_BG[risk] || RISK_BG.GREEN}`}>
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <div className="text-xl sm:text-2xl font-extrabold">
              {RISK_FACE[risk]} {risk} • Score {state.advisory?.score ?? 0}
            </div>
            <p className="mt-1 font-semibold text-base sm:text-lg">{verdict}</p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => (speaking ? stopSpeak() : speak(verdict))}
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-black/20 hover:bg-black/30 font-bold min-h-[48px]"
            >
              {speaking ? <VolumeX className="w-5 h-5" /> : <Volume2 className="w-5 h-5" />}
              {speaking ? translate(lang, 'stopSpeak') : translate(lang, 'listen')}
            </button>
            {(risk === 'ORANGE' || risk === 'RED') && (
              <a
                href="tel:1962"
                className="inline-flex items-center gap-2 px-4 py-2.5 rounded-full bg-white text-[#B71C1C] font-extrabold shadow min-h-[48px]"
              >
                <Phone className="w-5 h-5" />
                {translate(lang, 'callVet')}
              </a>
            )}
          </div>
        </div>
      </div>

      {/* Easy Picture Cards */}
      <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-lg font-bold">{translate(lang, 'easyTitle')}</h2>
          <select
            aria-label={translate(lang, 'speciesLabel')}
            value={state.species}
            onChange={(e) => state.setSpecies(e.target.value as any)}
            className="rounded-xl border border-slate-300 px-3 py-2 text-sm font-semibold min-h-[44px]"
          >
            <option value="cow">{translate(lang, 'speciesCow')}</option>
            <option value="buffalo">{translate(lang, 'speciesBuffalo')}</option>
            <option value="goat">{translate(lang, 'speciesGoat')}</option>
            <option value="sheep">{translate(lang, 'speciesSheep')}</option>
            <option value="poultry">{translate(lang, 'speciesPoultry')}</option>
          </select>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          {[
            { key: 'panting', icon: '🐄💨', label: translate(lang, 'signBreathing') },
            { key: 'reduced feed', icon: '🍽️❌', label: translate(lang, 'signNotEating') },
            { key: 'reduced milk or eggs', icon: '🥛⬇️', label: translate(lang, 'signLessMilk') },
            { key: 'lethargy', icon: '😴', label: translate(lang, 'signWeak') },
          ].map((c) => {
            const active = state.signs.includes(c.key);
            return (
              <button
                key={c.key}
                type="button"
                onClick={() => state.toggleSign(c.key)}
                className={`min-h-[96px] rounded-2xl p-3 border-2 flex flex-col items-center justify-center gap-1.5 font-bold text-sm transition ${
                  active
                    ? 'bg-[#2E7D32] text-white border-[#1B5E20] shadow-md'
                    : 'bg-[#FAF7F0] text-[#1F2933] border-slate-200 hover:border-emerald-400'
                }`}
              >
                <span className="text-2xl">{c.icon}</span>
                <span className="text-center leading-tight">{c.label}</span>
              </button>
            );
          })}
        </div>

        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <div className="text-sm font-bold mb-2">💧 {translate(lang, 'waterLabel')}</div>
            <div className="grid grid-cols-3 gap-2">
              {(['adequate', 'limited', 'none'] as const).map((w) => (
                <button
                  key={w}
                  type="button"
                  onClick={() => state.setWater(w)}
                  className={`py-3 px-2 rounded-xl border font-bold text-xs sm:text-sm min-h-[48px] ${
                    state.water === w
                      ? 'bg-[#2E7D32] text-white border-[#1B5E20]'
                      : 'bg-slate-50 border-slate-200'
                  }`}
                >
                  {w === 'adequate'
                    ? translate(lang, 'waterAdequate')
                    : w === 'limited'
                    ? translate(lang, 'waterLimited')
                    : translate(lang, 'waterNone')}
                </button>
              ))}
            </div>
          </div>

          <div>
            <div className="text-sm font-bold mb-2">🌳 {translate(lang, 'shadeLabel')}</div>
            <div className="grid grid-cols-3 gap-2">
              {(['shaded and ventilated', 'partial', 'none'] as const).map((sh) => (
                <button
                  key={sh}
                  type="button"
                  onClick={() => state.setShade(sh)}
                  className={`py-3 px-2 rounded-xl border font-bold text-xs sm:text-sm min-h-[48px] ${
                    state.shade === sh
                      ? 'bg-[#2E7D32] text-white border-[#1B5E20]'
                      : 'bg-slate-50 border-slate-200'
                  }`}
                >
                  {sh === 'shaded and ventilated'
                    ? translate(lang, 'shadeFull')
                    : sh === 'partial'
                    ? translate(lang, 'shadePartial')
                    : translate(lang, 'shadeNone')}
                </button>
              ))}
            </div>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-3 pt-2">
          <button
            type="button"
            onClick={state.onSaveObservation}
            className="px-5 py-3 rounded-xl bg-[#2E7D32] text-white font-bold hover:bg-[#1B5E20] min-h-[48px]"
          >
            {translate(lang, 'saveObservation')}
          </button>
          {state.saveStatus && <span className="text-sm font-semibold text-emerald-800">{state.saveStatus}</span>}
        </div>
      </div>
    </div>
  );
};

export const AdvisoryPage: React.FC<{ lang: Lang; state: AdvisoryState }> = ({ lang, state }) => {
  const adv = state.advisory;
  const risk = adv?.risk_level || 'GREEN';
  return (
    <div className="space-y-5">
      <div className={`rounded-2xl p-5 shadow ${RISK_BG[risk] || RISK_BG.GREEN}`}>
        <div className="text-xl font-extrabold">
          {RISK_FACE[risk]} {risk} • THI {adv?.thi ?? '--'} ({adv?.thi_label ?? '--'})
        </div>
        <div className="mt-1 font-semibold">{adv?.verdict_text || translate(lang, `risk${risk}` as any)}</div>
      </div>

      {/* Why this level? */}
      <details className="bg-white rounded-2xl p-4 border border-slate-200 shadow-sm" open>
        <summary className="font-bold cursor-pointer text-base">{translate(lang, 'whyLevel')}</summary>
        <ul className="mt-3 space-y-1.5 text-sm">
          {(adv?.breakdown || []).map((b: any, idx: number) => (
            <li key={idx} className="flex justify-between border-b border-slate-100 pb-1">
              <span>{b.factor}</span>
              <span className="font-bold">{b.points}</span>
            </li>
          ))}
        </ul>
      </details>

      {/* Detailed Numeric Inputs */}
      <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <label className="text-sm font-semibold">
          {translate(lang, 'respLabel')}
          <input
            type="number"
            min={0}
            max={200}
            value={state.respRate}
            onChange={(e) => state.setRespRate(Number(e.target.value))}
            className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2"
          />
        </label>
        <label className="text-sm font-semibold">
          {translate(lang, 'bodyTempLabel')}
          <input
            type="number"
            step="0.1"
            min={35}
            max={45}
            value={state.bodyTemp}
            onChange={(e) => state.setBodyTemp(Number(e.target.value))}
            className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2"
          />
        </label>
        <label className="text-sm font-semibold">
          {translate(lang, 'feedDropLabel')}
          <input
            type="number"
            min={0}
            max={100}
            value={state.feedDrop}
            onChange={(e) => state.setFeedDrop(Number(e.target.value))}
            className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2"
          />
        </label>
        <label className="text-sm font-semibold">
          {translate(lang, 'milkDropLabel')}
          <input
            type="number"
            min={0}
            max={100}
            value={state.milkDrop}
            onChange={(e) => state.setMilkDrop(Number(e.target.value))}
            className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2"
          />
        </label>
      </div>

      {/* Fertility Outlook */}
      <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm">
        <h3 className="font-bold text-base mb-2">{translate(lang, 'fertilityTitle')}</h3>
        <div className="grid sm:grid-cols-2 gap-3 text-sm">
          <div className="p-3 rounded-xl bg-slate-50">
            <div className="text-slate-500">{translate(lang, 'bandLabel')}</div>
            <div className="font-bold text-base">{adv?.fertility?.risk_band ?? 'Low'}</div>
          </div>
          <div className="p-3 rounded-xl bg-slate-50">
            <div className="text-slate-500">{translate(lang, 'conceptionDropLabel')}</div>
            <div className="font-bold text-base">{adv?.fertility?.conception_drop_pct ?? 0}%</div>
          </div>
        </div>
        <p className="mt-3 text-sm text-slate-700">{adv?.fertility?.localized_action}</p>
        <p className="mt-1 text-xs text-slate-500">{adv?.fertility?.limitation}</p>
      </div>
    </div>
  );
};

export const WeatherPage: React.FC<{ lang: Lang; state: AdvisoryState }> = ({ lang, state }) => {
  const w = state.weather;
  return (
    <div className="space-y-5">
      <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="text-xs font-bold uppercase tracking-wide text-emerald-700">
            {translate(lang, 'weatherSource')}: {w?.source || 'Open-Meteo'} •{' '}
            <span className="px-2 py-0.5 rounded bg-emerald-100 text-emerald-900">
              {w?.status || 'DEMO'}
            </span>
          </div>
          <div className="text-sm text-slate-600 mt-1">
            {state.locationName} ({state.lat.toFixed(3)}, {state.lon.toFixed(3)}) •{' '}
            {translate(lang, 'weatherFreshness')}: {w?.freshness || '--'}
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => state.setLocation('Nagpur', 21.1458, 79.0882)}
            className="px-3 py-2 rounded-xl border border-slate-300 text-sm font-semibold"
          >
            Nagpur
          </button>
          <button
            type="button"
            onClick={() => state.setLocation('Butibori', 20.9667, 78.9333)}
            className="px-3 py-2 rounded-xl border border-slate-300 text-sm font-semibold"
          >
            Butibori
          </button>
          <button
            type="button"
            onClick={state.onUseGps}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-[#2E7D32] text-white text-sm font-semibold"
          >
            <MapPin className="w-4 h-4" />
            {translate(lang, 'useGps')}
          </button>
        </div>
      </div>

      {w?.warning && (
        <div className="rounded-xl bg-amber-50 border border-amber-300 p-3 text-sm text-amber-900">
          {w.warning}
        </div>
      )}

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: translate(lang, 'tempLabel'), val: `${w?.current?.temp_c ?? '--'} °C` },
          { label: translate(lang, 'rhLabel'), val: `${w?.current?.rh_pct ?? '--'}%` },
          { label: translate(lang, 'thiLabel'), val: `${w?.current?.thi ?? '--'}` },
          { label: translate(lang, 'peakThi72'), val: `${w?.peak_thi_72h ?? '--'}` },
        ].map((m) => (
          <div key={m.label} className="bg-white rounded-2xl p-4 border border-slate-200 shadow-sm">
            <div className="text-xs text-slate-500 font-semibold">{m.label}</div>
            <div className="text-2xl font-extrabold mt-1">{m.val}</div>
          </div>
        ))}
      </div>

      <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm">
        <h3 className="font-bold text-base mb-3">{translate(lang, 'forecast24hTitle')}</h3>
        <ThiChart points={w?.hourly_72h || []} />
      </div>

      <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-3">
        <h3 className="font-bold text-base flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 text-amber-600" />
          {translate(lang, 'alertsTitle')}
        </h3>
        {state.alerts.length === 0 ? (
          <p className="text-sm text-slate-500">{translate(lang, 'noAlertsMsg')}</p>
        ) : (
          state.alerts.map((al) => (
            <div
              key={al.id}
              className="flex flex-wrap items-center justify-between gap-2 p-3 rounded-xl bg-slate-50 border border-slate-200"
            >
              <div className="text-sm">
                <span className="font-bold">{al.risk_level}</span> — {al.message}
              </div>
              {al.acknowledged ? (
                <span className="inline-flex items-center gap-1 text-xs font-bold text-emerald-700">
                  <CheckCircle2 className="w-4 h-4" /> {translate(lang, 'acknowledged')}
                </span>
              ) : (
                <button
                  type="button"
                  onClick={() => state.onAckAlert(al.id)}
                  className="px-3 py-1.5 rounded-lg bg-[#2E7D32] text-white text-xs font-bold"
                >
                  {translate(lang, 'acknowledge')}
                </button>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
};
