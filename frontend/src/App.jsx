import { useEffect, useState } from 'react';
import { getClusterBackground, getClusters, getModels, predict } from './api/client.js';
import ProfileForm from './features/profile/ProfileForm.jsx';
import { DEFAULT_PROFILE } from './features/profile/profileFields.js';
import ClusteringPanel from './features/clustering/ClusteringPanel.jsx';
import PredictionPanel from './features/prediction/PredictionPanel.jsx';

export default function App() {
  const [profile, setProfile] = useState(DEFAULT_PROFILE);
  const [tab, setTab] = useState('prediction');
  const [models, setModels] = useState([]);
  const [modelId, setModelId] = useState('');
  const [catalog, setCatalog] = useState({ status: 'loading' });
  const [catalogAttempt, setCatalogAttempt] = useState(0);
  const [prediction, setPrediction] = useState({ status: 'idle' });
  const [clusters, setClusters] = useState({ status: 'idle' });

  useEffect(() => {
    let active = true;
    getModels()
      .then((options) => {
        if (!active) return;
        setModels(options);
        setModelId(options[0]?.id || '');
        setCatalog({ status: 'ready' });
      })
      .catch((error) => {
        if (active) setCatalog({ status: 'error', message: error.message });
      });
    return () => { active = false; };
  }, [catalogAttempt]);

  function reloadModels() {
    setCatalog({ status: 'loading' });
    setCatalogAttempt(catalogAttempt + 1);
  }

  function updateProfile(field, value) {
    setProfile((current) => ({ ...current, [field]: value }));
    setPrediction({ status: 'idle' });
    setClusters((current) => ({ status: 'idle', background: current.background }));
  }

  function selectModel(id) {
    setModelId(id);
    setPrediction({ status: 'idle' });
  }

  async function runPrediction() {
    setPrediction({ status: 'loading' });
    try {
      const result = await predict(modelId, profile);
      setPrediction({ status: 'ready', result });
    } catch (error) {
      setPrediction({ status: 'error', message: error.message });
    }
  }

  async function runClustering() {
    const cachedBackground = clusters.background;
    setClusters({ status: 'loading', background: cachedBackground });
    try {
      const [result, background] = await Promise.all([
        getClusters(profile),
        cachedBackground || getClusterBackground(),
      ]);
      setClusters({ status: 'ready', result, background });
    } catch (error) {
      setClusters({ status: 'error', message: error.message, background: cachedBackground });
    }
  }

  function runBoth() {
    runPrediction();
    runClustering();
  }

  const busy = prediction.status === 'loading' || clusters.status === 'loading';

  return (
    <>
      <header className="site-header">
        <div className="shell"><span className="site-dot" />Nhập môn Khoa học Dữ liệu</div>
      </header>
      <main className="shell">
        <div className="intro">
          <h1>Phân loại và phân cụm hành vi mạng xã hội</h1>
          <p>Khám phá dữ liệu sử dụng mạng xã hội của thanh thiếu niên.</p>
        </div>
        <ProfileForm
          profile={profile}
          onChange={updateProfile}
          onSubmit={runBoth}
          disabled={busy || !modelId}
          busy={busy}
        />
        <section className="panel analysis" aria-label="Kết quả phân tích">
          <div className="tabs" role="group" aria-label="Chọn phân tích">
            <button type="button" id="prediction-tab" aria-pressed={tab === 'prediction'}
              onClick={() => setTab('prediction')}>Dự đoán nhãn trầm cảm</button>
            <button type="button" id="clustering-tab" aria-pressed={tab === 'clustering'}
              onClick={() => setTab('clustering')}>Phân cụm hành vi</button>
          </div>
          {tab === 'prediction' ? (
            <PredictionPanel
              models={models}
              modelId={modelId}
              selectModel={selectModel}
              catalog={catalog}
              reloadModels={reloadModels}
              run={runPrediction}
              state={prediction}
            />
          ) : (
            <ClusteringPanel state={clusters} run={runClustering} />
          )}
        </section>
      </main>
    </>
  );
}
