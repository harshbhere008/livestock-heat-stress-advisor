/** IndexedDB offline storage for pending observations and cached advisories/weather. */

export interface OfflineObservation {
  client_sync_id: string;
  animal_tag: string;
  species: 'cow' | 'buffalo' | 'goat' | 'sheep' | 'poultry';
  status: 'Lactating' | 'Pregnant' | 'Dry' | 'Heifer';
  signs: string[];
  temp_c: number;
  rh_pct: number;
  water_access: 'adequate' | 'limited' | 'none';
  shelter: 'shaded and ventilated' | 'partial' | 'none';
  resp_rate: number;
  body_temp_c: number;
  feed_drop_pct: number;
  milk_drop_pct: number;
  notes: string;
  saved_at: string;
}

const DB_NAME = 'livestock_heat_offline_db';
const DB_VERSION = 1;
const STORE_QUEUE = 'pending_observations';
const STORE_CACHE = 'cached_data';

function openDb(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    if (typeof indexedDB === 'undefined') {
      reject(new Error('IndexedDB unavailable'));
      return;
    }
    const req = indexedDB.open(DB_NAME, DB_VERSION);
    req.onupgradeneeded = () => {
      const db = req.result;
      if (!db.objectStoreNames.contains(STORE_QUEUE)) {
        db.createObjectStore(STORE_QUEUE, { keyPath: 'client_sync_id' });
      }
      if (!db.objectStoreNames.contains(STORE_CACHE)) {
        db.createObjectStore(STORE_CACHE, { keyPath: 'key' });
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

export async function queueOfflineObservation(obs: OfflineObservation): Promise<void> {
  const db = await openDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_QUEUE, 'readwrite');
    tx.objectStore(STORE_QUEUE).put(obs);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
}

export async function getPendingObservations(): Promise<OfflineObservation[]> {
  try {
    const db = await openDb();
    return await new Promise((resolve, reject) => {
      const tx = db.transaction(STORE_QUEUE, 'readonly');
      const req = tx.objectStore(STORE_QUEUE).getAll();
      req.onsuccess = () => resolve((req.result as OfflineObservation[]) || []);
      req.onerror = () => reject(req.error);
    });
  } catch {
    return [];
  }
}

export async function removePendingObservation(clientSyncId: string): Promise<void> {
  const db = await openDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_QUEUE, 'readwrite');
    tx.objectStore(STORE_QUEUE).delete(clientSyncId);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
}

export async function setOfflineCache(key: string, value: unknown): Promise<void> {
  try {
    const db = await openDb();
    await new Promise<void>((resolve, reject) => {
      const tx = db.transaction(STORE_CACHE, 'readwrite');
      tx.objectStore(STORE_CACHE).put({ key, value, updated_at: new Date().toISOString() });
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
    });
  } catch {
    // Fallback to localStorage if IndexedDB is blocked
    try {
      localStorage.setItem(`lhsa_${key}`, JSON.stringify(value));
    } catch {
      // ignore storage quota errors
    }
  }
}

export async function getOfflineCache<T>(key: string): Promise<T | null> {
  try {
    const db = await openDb();
    const record = await new Promise<{ value: T } | undefined>((resolve, reject) => {
      const tx = db.transaction(STORE_CACHE, 'readonly');
      const req = tx.objectStore(STORE_CACHE).get(key);
      req.onsuccess = () => resolve(req.result as { value: T } | undefined);
      req.onerror = () => reject(req.error);
    });
    if (record) return record.value;
  } catch {
    // ignore
  }
  try {
    const raw = localStorage.getItem(`lhsa_${key}`);
    return raw ? (JSON.parse(raw) as T) : null;
  } catch {
    return null;
  }
}
