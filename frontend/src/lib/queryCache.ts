interface CacheEntry<T> {
  data: T;
  updatedAt: number;
}

const store = new Map<string, CacheEntry<unknown>>();
const inflight = new Map<string, Promise<unknown>>();
const listeners = new Set<() => void>();

export function getCachedData<T>(key: string): T | null {
  const entry = store.get(key);
  return entry ? (entry.data as T) : null;
}

export async function fetchWithCache<T>(
  key: string,
  fetcher: () => Promise<T>,
  ttlMs = 60_000,
  force = false
): Promise<T> {
  const existing = store.get(key);
  if (!force && existing && Date.now() - existing.updatedAt < ttlMs) {
    return existing.data as T;
  }

  const running = inflight.get(key);
  if (running) {
    return running as Promise<T>;
  }

  const promise = fetcher()
    .then((data) => {
      store.set(key, { data, updatedAt: Date.now() });
      return data;
    })
    .finally(() => {
      inflight.delete(key);
    });

  inflight.set(key, promise);
  return promise;
}

export function invalidateAllClientCache(): void {
  store.clear();
  listeners.forEach((cb) => cb());
}

export function subscribeCacheInvalidation(cb: () => void): () => void {
  listeners.add(cb);
  return () => {
    listeners.delete(cb);
  };
}
