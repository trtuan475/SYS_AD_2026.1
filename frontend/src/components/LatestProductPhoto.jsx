import { useEffect, useState } from 'react';
import { api } from '../api/client.js';

export default function LatestProductPhoto({ className, loading }) {
  const [photos, setPhotos] = useState([]);

  useEffect(() => {
    const controller = new AbortController();
    // The catalog returns active products from newest to oldest.
    api('/products?limit=12', { signal: controller.signal })
      .then(({ data }) => setPhotos(data.flatMap((product) => product.images ?? []).filter(Boolean)))
      .catch(() => {});
    return () => controller.abort();
  }, []);

  const [photo] = photos;

  return (
    <div className={className} aria-hidden="true">
      {photo && (
        <img
          key={photo}
          src={photo}
          alt=""
          loading={loading}
          onError={() => setPhotos((current) => current.filter((url) => url !== photo))}
        />
      )}
    </div>
  );
}
