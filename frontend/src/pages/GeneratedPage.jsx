import React, { useEffect, useState } from 'react';

const GeneratedPage = () => {
  const [images, setImages] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchImages = async () => {
      try {
        const backendBase = (process.env.REACT_APP_BACKEND_URL && process.env.REACT_APP_BACKEND_URL.replace(/\/$/, '')) || `${window.location.protocol}//${window.location.hostname}:8001`;

        // Try to fetch JSON from backend first. If parsing fails (not JSON or body already used), fall back.
        let apiRes;
        try {
          apiRes = await fetch(`${backendBase}/api/generated`);
          if (apiRes && apiRes.ok) {
            try {
              const json = await apiRes.json();
              if (json && Array.isArray(json.images) && json.images.length > 0) {
                const imgs = json.images.map((u) => (u.startsWith('http') ? u : `${backendBase}${u.startsWith('/') ? '' : '/'}${u}`));
                setImages(imgs);
                setLoading(false);
                return;
              }
            } catch (jsonErr) {
              // JSON parse failed or body already consumed — log and continue to fallback
              // eslint-disable-next-line no-console
              console.warn('api/generated did not return JSON or could not be parsed:', jsonErr);
            }
          }
        } catch (fetchErr) {
          // Couldn't reach API endpoint — will try directory listing
          // eslint-disable-next-line no-console
          console.warn('Failed to fetch /api/generated:', fetchErr);
        }

        // Fallback: try to fetch the images directory listing from the backend
        try {
          const dirRes = await fetch(`${backendBase}/files/Images/`);
          if (!dirRes.ok) throw new Error('No images directory found on backend');
          const txt = await dirRes.text();

          const parser = new DOMParser();
          const doc = parser.parseFromString(txt, 'text/html');
          const anchors = Array.from(doc.querySelectorAll('a'));
          const imgs = Array.from(doc.querySelectorAll('img'));

          const found = new Set();
          anchors.forEach((a) => {
            const href = a.getAttribute('href');
            if (href && href.match(/\.(png|jpe?g|gif|webp|svg)$/i)) {
              const url = href.startsWith('http') ? href : `${backendBase}${href.startsWith('/') ? '' : '/'}files/Images/${href}`;
              found.add(url);
            }
          });
          imgs.forEach((i) => {
            const src = i.getAttribute('src');
            if (src) {
              const url = src.startsWith('http') ? src : `${backendBase}${src.startsWith('/') ? '' : '/'}files/Images/${src}`;
              found.add(url);
            }
          });

          setImages(Array.from(found));
        } catch (dirErr) {
          setError(dirErr.message || String(dirErr));
        }
      } catch (err) {
        setError(err.message || String(err));
      } finally {
        setLoading(false);
      }
    };

    fetchImages();
  }, []);

  if (loading) return <div className="p-6">Loading generated images…</div>;
  if (error) return <div className="p-6 text-red-600">Error: {error}</div>;

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-4">Generated</h1>

      <section className="mb-8">
        <h2 className="text-xl font-semibold mb-2">Images</h2>
        {images.length === 0 ? (
          <p className="text-sm text-slate-600">No generated images found.</p>
        ) : (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {images.map((src) => (
              <div key={src} className="rounded border p-2 bg-white">
                <img src={src} alt={src} className="object-contain w-full h-40" />
                <a href={src} target="_blank" rel="noreferrer" className="text-xs text-blue-600 mt-2 block">Open image</a>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
};

export default GeneratedPage;
