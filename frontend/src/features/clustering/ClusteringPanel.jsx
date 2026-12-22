import { lazy, Suspense } from 'react';

const ClusterChart = lazy(() => import('./ClusterChart.jsx'));

export default function ClusteringPanel({ state, run }) {
  const loading = state.status === 'loading';
  const view = state.result?.views[0];
  return (
    <div className="result-panel" id="clustering-panel" aria-labelledby="clustering-tab">
      <div className="result-controls">
        <button type="button" className="primary" disabled={loading} onClick={run}>
          {loading ? 'Đang gán cụm…' : 'Gán cụm hành vi'}
        </button>
      </div>
      <p className="muted">K-means dùng giờ sử dụng mạng xã hội, thời gian nhìn màn hình trước khi ngủ, giờ ngủ và hoạt động thể chất để gán cụm.</p>
      {state.status === 'error' && <p className="error" role="alert">{state.message}</p>}
      {view && (
        <Suspense fallback={<p role="status">Đang tải biểu đồ…</p>}>
          <ClusterChart view={view} groups={state.background[view.view]} />
        </Suspense>
      )}
    </div>
  );
}
