import { Suspense, lazy, useEffect } from 'react';
import { assetById } from '../catalog/catalog';
import { Library } from './Library';
import { Link, usePath } from './router';

// the 3D engine is only fetched once a model is opened
const Viewer = lazy(() => import('./Viewer').then((m) => ({ default: m.Viewer })));

export function App() {
  const path = usePath();
  const id = path.match(/^\/modell\/([\w-]+)/)?.[1];
  const asset = id ? assetById(id) : undefined;

  useEffect(() => {
    document.title = asset ? `${asset.name} – Vitrine` : 'Vitrine';
  }, [asset]);

  if (asset)
    return (
      <Suspense fallback={<div className="viewer-wait">Viewer lädt …</div>}>
        <Viewer key={asset.id} asset={asset} />
      </Suspense>
    );
  if (path !== '/')
    return (
      <main className="missing">
        <h1>Dieses Fach gibt es nicht.</h1>
        <Link href="/" className="button">Zur Bibliothek</Link>
      </main>
    );
  return <Library />;
}
