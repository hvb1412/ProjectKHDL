import { useEffect, useRef, useState } from 'react';
import Plotly from 'plotly.js-gl2d-dist-min';

const clusterColors = ['#246bb5', '#2b926b', '#8a56ba'];

export default function ClusterChart({ view, groups }) {
  const chart = useRef(null);
  const [error, setError] = useState('');

  useEffect(() => {
    const element = chart.current;
    return () => Plotly.purge(element);
  }, []);

  useEffect(() => {
    const element = chart.current;
    const traces = groups.map((group, index) => ({
      type: 'scattergl',
      mode: 'markers',
      name: group.name,
      x: group.x,
      y: group.y,
      marker: { size: 5, opacity: 0.42, color: clusterColors[index % clusterColors.length] },
      hovertemplate: 'PCA 1: %{x:.2f}<br>PCA 2: %{y:.2f}<extra>%{fullData.name}</extra>',
    }));

    traces.push({
      type: 'scatter',
      mode: 'markers',
      name: 'Người dùng hiện tại',
      x: [view.point[0]],
      y: [view.point[1]],
      marker: { size: 15, symbol: 'star', color: '#e97338', line: { color: '#87390c', width: 1 } },
      hovertemplate: 'PCA 1: %{x:.2f}<br>PCA 2: %{y:.2f}<extra>Người dùng hiện tại</extra>',
    });

    const layout = {
      height: 305,
      margin: { l: 46, r: 12, t: 12, b: 48 },
      showlegend: false,
      xaxis: { title: { text: 'Thành phần chính 1' }, automargin: true },
      yaxis: { title: { text: 'Thành phần chính 2' }, automargin: true },
      font: { family: 'system-ui, sans-serif' },
    };

    let active = true;
    setError('');
    Plotly.react(element, traces, layout, { responsive: true, displayModeBar: false })
      .catch(() => {
        if (active) {
          setError('Không hiển thị được biểu đồ trên trình duyệt này.');
        }
      });

    return () => { active = false; };
  }, [groups, view]);

  return (
    <section className="cluster-chart">
      <h3>{view.title}</h3>
      <p aria-live="polite"><span className="star" aria-hidden="true">★</span> Hồ sơ thuộc {view.cluster_name}</p>
      {error && <p className="error" role="alert">{error}</p>}
      <div className="plot" ref={chart} aria-label={`Biểu đồ ${view.title}`} />
      <ul className="chart-legend">
        {groups.map((group, index) => (
          <li key={group.cluster_id}>
            <span
              className="legend-dot"
              style={{ background: clusterColors[index % clusterColors.length] }}
              aria-hidden="true"
            />
            {group.name}
          </li>
        ))}
      </ul>
      <p className="muted">{view.method} với k = {view.k}. Biểu đồ dùng hai thành phần chính PCA.</p>
    </section>
  );
}
