import { lazy, Suspense } from 'react';

const ClusterChart = lazy(() => import('./ClusterChart.jsx'));

export default function ClusteringPanel({ state, run }) {
  const loading = state.status === 'loading';
  return (
    <div className="result-panel" id="clustering-panel" aria-labelledby="clustering-tab">
      <div className="result-controls">
        <button type="button" className="primary" disabled={loading} onClick={run}>
          {loading ? 'Đang gán cụm…' : 'Gán cụm hành vi'}
        </button>
      </div>
      {state.status === 'idle' && <p className="muted">Gán cụm để xem hồ sơ thuộc nhóm nào trong từng góc nhìn.</p>}
      {state.status === 'error' && <p className="error" role="alert">{state.message}</p>}
      {state.result && (
        <>
          <div className="persona" aria-live="polite">
            <h3>Persona tổng hợp</h3>
            <p>{state.result.persona}</p>
          </div>
          <Suspense fallback={<p role="status">Đang tải biểu đồ…</p>}>
            <div className="chart-grid">
              {state.result.views.map((view) => (
                <ClusterChart key={view.view} view={view} groups={state.background[view.view]} />
              ))}
            </div>
          </Suspense>
        </>
      )}
    </div>
  );
}
