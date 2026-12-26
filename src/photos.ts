/** Photos of real knitting. They live in this browser and are never uploaded. */
export interface Photo {
  id: number;
  lesson: string;
  date: string;
  blob: Blob;
}

const MAX_SIDE = 1000;

const wrap = <T>(r: IDBRequest<T>) =>
  new Promise<T>((ok, no) => {
    r.onsuccess = () => ok(r.result);
    r.onerror = () => no(r.error);
  });

function open(): Promise<IDBDatabase> {
  const r = indexedDB.open('knit-with-pip', 1);
  r.onupgradeneeded = () => r.result.createObjectStore('photos', { keyPath: 'id', autoIncrement: true });
  return wrap(r);
}

async function withStore<T>(mode: IDBTransactionMode, fn: (s: IDBObjectStore) => IDBRequest<T>): Promise<T> {
  const db = await open();
  try {
    const tx = db.transaction('photos', mode);
    const saved = new Promise<void>((ok, no) => {
      tx.oncomplete = () => ok();
      tx.onerror = tx.onabort = () => no(tx.error);
    });
    const result = await wrap(fn(tx.objectStore('photos')));
    await saved;
    return result;
  } finally {
    db.close();
  }
}

/** Scales big camera photos down so they don't fill the phone. */
async function shrink(file: Blob): Promise<Blob> {
  const img = await createImageBitmap(file, { imageOrientation: 'from-image' });
  const k = Math.min(1, MAX_SIDE / Math.max(img.width, img.height));
  const c = document.createElement('canvas');
  c.width = Math.round(img.width * k);
  c.height = Math.round(img.height * k);
  c.getContext('2d')!.drawImage(img, 0, 0, c.width, c.height);
  img.close();
  return new Promise((ok, no) => c.toBlob((b) => (b ? ok(b) : no(new Error('Could not save that picture'))), 'image/jpeg', 0.85));
}

export async function addPhoto(file: Blob, lesson: string): Promise<void> {
  const blob = await shrink(file);
  await withStore('readwrite', (s) => s.add({ lesson, date: new Date().toISOString(), blob }));
}

export const listPhotos = async (): Promise<Photo[]> => (await withStore<Photo[]>('readonly', (s) => s.getAll())).reverse();

export const removePhoto = (id: number) => withStore('readwrite', (s) => s.delete(id));
