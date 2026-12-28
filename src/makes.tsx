import { useEffect, useState } from 'preact/hooks';
import { listPhotos, removePhoto, type Photo } from './photos';
import { Title } from './ui';

type Shown = Photo & { url: string };

export function Makes() {
  const [photos, setPhotos] = useState<Shown[] | undefined>();
  const [asking, setAsking] = useState<number | undefined>();
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let urls: string[] = [];
    let gone = false;
    listPhotos().then(
      (list) => {
        if (gone) return;
        const shown = list.map((p) => ({ ...p, url: URL.createObjectURL(p.blob) }));
        urls = shown.map((s) => s.url);
        setPhotos(shown);
      },
      () => setFailed(true),
    );
    return () => {
      gone = true;
      urls.forEach((u) => URL.revokeObjectURL(u));
    };
  }, []);

  const drop = async (id: number) => {
    try {
      await removePhoto(id);
      setPhotos((l) => l?.filter((p) => p.id !== id));
    } catch {
      setFailed(true);
    }
    setAsking(undefined);
  };

  return (
    <div class="ui">
      <Title name="makes" text="Things you made" sub="They stay on this device, just for you." />
      <div class="makes">
        {failed && <p class="empty">This browser won’t let Pip open your photos. Private browsing can cause that.</p>}
        {photos?.length === 0 && <p class="empty">Nothing here yet. Finish a lesson, then keep a photo of your knitting.</p>}
        {photos?.map((p) => (
          <figure key={p.id}>
            <img src={p.url} alt={`Your ${p.lesson.toLowerCase()}`} />
            <figcaption>
              <span>
                <b>{p.lesson}</b>
                {new Date(p.date).toLocaleDateString(undefined, { day: 'numeric', month: 'long' })}
              </span>
              {asking === p.id ? (
                <span class="ask">
                  <button class="small" onClick={() => drop(p.id)}>
                    Delete it
                  </button>
                  <button class="small" onClick={() => setAsking(undefined)}>
                    Keep it
                  </button>
                </span>
              ) : (
                <button class="small" onClick={() => setAsking(p.id)} aria-label={`Delete photo of your ${p.lesson.toLowerCase()}`}>
                  Delete
                </button>
              )}
            </figcaption>
          </figure>
        ))}
      </div>
    </div>
  );
}
