import { useEffect, useState } from 'react';
import { api } from '../api/client.js';

export default function HomePage() {
  const [backend, setBackend] = useState('checking…');
  const [db, setDb] = useState('checking…');

  useEffect(() => {
    api('/health').then(() => setBackend('up')).catch(() => setBackend('down'));
    api('/health/db').then(() => setDb('up')).catch(() => setDb('down'));
  }, []);

  return (
    <main style={{ fontFamily: 'system-ui, sans-serif', padding: 32 }}>
      <h1>Hello — Online Clothing Shop</h1>
      <p>Backend: <strong>{backend}</strong></p>
      <p>Database: <strong>{db}</strong></p>
    </main>
  );
}
