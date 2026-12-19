import { useState } from 'react';
import { Lang } from '../i18n/translations';

const LOCALE_MAP: Record<Lang, string> = {
  en: 'en-IN',
  hi: 'hi-IN',
  mr: 'mr-IN',
};

export function useVoice(lang: Lang) {
  const [listening, setListening] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [voiceError, setVoiceError] = useState<string | null>(null);

  const speak = (text: string) => {
    setVoiceError(null);
    if (typeof window === 'undefined' || !('speechSynthesis' in window)) {
      setVoiceError('Text-to-speech not supported in this browser.');
      return;
    }
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = LOCALE_MAP[lang];
    utter.rate = 0.92;
    utter.onstart = () => setSpeaking(true);
    utter.onend = () => setSpeaking(false);
    utter.onerror = () => setSpeaking(false);
    window.speechSynthesis.speak(utter);
  };

  const stopSpeaking = () => {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    setSpeaking(false);
  };

  const startRecognition = (onTranscript: (text: string) => void) => {
    setVoiceError(null);
    const win = window as unknown as {
      SpeechRecognition?: new () => any;
      webkitSpeechRecognition?: new () => any;
    };
    const Rec = win.SpeechRecognition || win.webkitSpeechRecognition;
    if (!Rec) {
      setVoiceError('Browser speech recognition unsupported. Please type or tap cards.');
      return;
    }
    const rec = new Rec();
    rec.lang = LOCALE_MAP[lang];
    rec.interimResults = false;
    setListening(true);
    rec.onresult = (event: any) => {
      const txt = event?.results?.[0]?.[0]?.transcript || '';
      onTranscript(txt);
      setListening(false);
    };
    rec.onerror = (ev: any) => {
      setVoiceError(`Microphone fallback active (${ev?.error || 'unavailable'}). Type below.`);
      setListening(false);
    };
    rec.onend = () => setListening(false);
    rec.start();
  };

  return { listening, speaking, voiceError, speak, stopSpeaking, startRecognition };
}
