import React, { useState } from 'react';
import {
  Activity,
  BookOpen,
  Calculator,
  CloudSun,
  FileText,
  Home,
  LayoutDashboard,
  Menu,
  MessageSquare,
  Settings,
  ShoppingBag,
  Users,
  Wifi,
  WifiOff,
  X,
} from 'lucide-react';
import { Lang, translate, TranslationKey } from '../i18n/translations';

export type PageId =
  | 'landing'
  | 'dashboard'
  | 'advisory'
  | 'weather'
  | 'herd'
  | 'ai'
  | 'marketplace'
  | 'evidence'
  | 'economics'
  | 'reports'
  | 'settings';

interface LayoutProps {
  lang: Lang;
  setLang: (l: Lang) => void;
  page: PageId;
  setPage: (p: PageId) => void;
  isOnline: boolean;
  pendingCount: number;
  highContrast: boolean;
  children: React.ReactNode;
}

const NAV_ITEMS: { id: PageId; labelKey: TranslationKey; icon: React.ReactNode }[] = [
  { id: 'landing', labelKey: 'navLanding', icon: <Home className="w-4 h-4" /> },
  { id: 'dashboard', labelKey: 'navDashboard', icon: <LayoutDashboard className="w-4 h-4" /> },
  { id: 'advisory', labelKey: 'navAdvisory', icon: <Activity className="w-4 h-4" /> },
  { id: 'weather', labelKey: 'navWeather', icon: <CloudSun className="w-4 h-4" /> },
  { id: 'herd', labelKey: 'navHerd', icon: <Users className="w-4 h-4" /> },
  { id: 'ai', labelKey: 'navAi', icon: <MessageSquare className="w-4 h-4" /> },
  { id: 'marketplace', labelKey: 'navMarketplace', icon: <ShoppingBag className="w-4 h-4" /> },
  { id: 'evidence', labelKey: 'navEvidence', icon: <BookOpen className="w-4 h-4" /> },
  { id: 'economics', labelKey: 'navEconomics', icon: <Calculator className="w-4 h-4" /> },
  { id: 'reports', labelKey: 'navReports', icon: <FileText className="w-4 h-4" /> },
  { id: 'settings', labelKey: 'navSettings', icon: <Settings className="w-4 h-4" /> },
];

export const Layout: React.FC<LayoutProps> = ({
  lang,
  setLang,
  page,
  setPage,
  isOnline,
  pendingCount,
  highContrast,
  children,
}) => {
  const [drawerOpen, setDrawerOpen] = useState(false);

  return (
    <div
      className={`min-h-screen flex flex-col overflow-x-hidden ${
        highContrast ? 'bg-white text-black' : 'bg-[#FAF7F0] text-[#1F2933]'
      }`}
    >
      {/* Top SaaS Header */}
      <header className="sticky top-0 z-30 bg-gradient-to-r from-[#1B5E20] via-[#2E7D32] to-[#43A047] text-white shadow-md">
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setDrawerOpen(!drawerOpen)}
              className="lg:hidden p-2 rounded-lg bg-white/15 hover:bg-white/25 min-h-[44px] min-w-[44px] flex items-center justify-center"
              aria-label="Toggle navigation menu"
            >
              {drawerOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
            <button
              type="button"
              onClick={() => setPage('landing')}
              className="text-left focus:outline-none"
            >
              <div className="font-bold text-base sm:text-lg leading-tight">
                🐄 {translate(lang, 'appTitle')}
              </div>
              <div className="text-xs text-emerald-100 hidden sm:block">
                {translate(lang, 'appTagline')}
              </div>
            </button>
          </div>

          <div className="flex items-center gap-2">
            <span
              className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold ${
                isOnline ? 'bg-emerald-900/50 text-emerald-100' : 'bg-amber-500 text-slate-900'
              }`}
            >
              {isOnline ? <Wifi className="w-3.5 h-3.5" /> : <WifiOff className="w-3.5 h-3.5" />}
              {isOnline ? translate(lang, 'onlineBadge') : translate(lang, 'offlineBadge')}
              {pendingCount > 0 ? ` (${pendingCount})` : ''}
            </span>

            <div className="inline-flex rounded-lg bg-white/15 p-0.5" role="group" aria-label="Language selector">
              {(['en', 'hi', 'mr'] as Lang[]).map((code) => (
                <button
                  key={code}
                  type="button"
                  onClick={() => setLang(code)}
                  className={`px-2.5 py-1.5 rounded-md text-xs sm:text-sm font-bold transition ${
                    lang === code ? 'bg-white text-[#1B5E20]' : 'text-white hover:bg-white/10'
                  }`}
                >
                  {code === 'en' ? 'EN' : code === 'hi' ? 'हिंदी' : 'मराठी'}
                </button>
              ))}
            </div>
          </div>
        </div>
      </header>

      {!isOnline && (
        <div className="bg-amber-100 border-b border-amber-300 text-amber-950 text-sm px-4 py-2 text-center font-medium">
          {translate(lang, 'offlineBanner')}
        </div>
      )}

      <div className="max-w-7xl w-full mx-auto flex-1 flex gap-6 px-3 sm:px-6 py-5">
        {/* Desktop Sidebar */}
        <aside className="hidden lg:flex flex-col w-60 shrink-0 gap-1">
          {NAV_ITEMS.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => setPage(item.id)}
              className={`flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-semibold text-left transition ${
                page === item.id
                  ? 'bg-[#2E7D32] text-white shadow-sm'
                  : 'bg-white/80 text-[#1F2933] hover:bg-emerald-50 border border-slate-200/70'
              }`}
            >
              {item.icon}
              <span>{translate(lang, item.labelKey)}</span>
            </button>
          ))}
        </aside>

        {/* Mobile Drawer */}
        {drawerOpen && (
          <div className="fixed inset-0 z-40 lg:hidden flex">
            <div
              className="fixed inset-0 bg-black/40"
              onClick={() => setDrawerOpen(false)}
              aria-hidden="true"
            />
            <nav className="relative z-50 w-72 max-w-[85vw] bg-white h-full p-4 overflow-y-auto shadow-xl flex flex-col gap-1.5">
              <div className="font-bold text-[#1B5E20] pb-2 mb-2 border-b">
                {translate(lang, 'appTitle')}
              </div>
              {NAV_ITEMS.map((item) => (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => {
                    setPage(item.id);
                    setDrawerOpen(false);
                  }}
                  className={`flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-semibold text-left min-h-[48px] ${
                    page === item.id ? 'bg-[#2E7D32] text-white' : 'text-[#1F2933] hover:bg-emerald-50'
                  }`}
                >
                  {item.icon}
                  <span>{translate(lang, item.labelKey)}</span>
                </button>
              ))}
            </nav>
          </div>
        )}

        {/* Main Content */}
        <main className="flex-1 min-w-0">{children}</main>
      </div>

      <footer className="border-t border-slate-200 bg-white/80 py-4 px-4 text-center text-xs text-slate-600">
        {translate(lang, 'disclaimer')} — Team El Niño Resilience (PS-19)
      </footer>
    </div>
  );
};
