import class0 from '../../assets/class0.png';
import class1 from '../../assets/class1.png';

const percent = new Intl.NumberFormat('vi-VN', {
  style: 'percent', maximumFractionDigits: 1,
});

function PredictionResult({ result, label }) {
  const { probability, prediction } = result;
  const isPositive = prediction === 1;
  const predictedLabel = isPositive ? 'nhãn trầm cảm' : 'nhãn còn lại';

  return (
    <>
      <dl className="prediction-metrics">
        <div><dt>Xác suất nhãn trầm cảm</dt><dd>{percent.format(probability)}</dd></div>
        <div><dt>Xác suất nhãn còn lại</dt><dd>{percent.format(1 - probability)}</dd></div>
      </dl>
      <div className="prediction-result" aria-live="polite">
        <img src={isPositive ? class1 : class0} alt="" width="100" height="100" />
        <div>
          <p className="result-model">{label}</p>
          <h3>Mô hình dự đoán {predictedLabel}</h3>
          <progress max="1" value={probability} aria-label="Xác suất nhãn trầm cảm" />
        </div>
      </div>
    </>
  );
}

export default function PredictionPanel({
  models, modelId, selectModel, catalog, reloadModels, run, state,
}) {
  const loading = state.status === 'loading';
  const resultLabel = models.find((model) => model.id === state.result?.model_id)?.label;

  return (
    <div className="result-panel" id="prediction-panel" aria-labelledby="prediction-tab">
      <div className="result-controls">
        <div className="model-selection">
          <label htmlFor="model-id">Mô hình dự đoán</label>
          <select id="model-id" value={modelId} disabled={loading || catalog.status !== 'ready'}
            onChange={(event) => selectModel(event.target.value)}>
            {models.length === 0 && <option value="">Chọn mô hình</option>}
            {models.map((model) => <option value={model.id} key={model.id}>{model.label}</option>)}
          </select>
        </div>
        <button type="button" className="primary" disabled={loading || !modelId} onClick={run}>
          {loading ? 'Đang dự đoán…' : 'Dự đoán'}
        </button>
      </div>
      {catalog.status === 'loading' && <p role="status">Đang lấy danh sách mô hình…</p>}
      {catalog.status === 'error' && (
        <div>
          <p className="error" role="alert">{catalog.message}</p>
          <button type="button" className="secondary" onClick={reloadModels}>Tải lại mô hình</button>
        </div>
      )}
      {state.status === 'error' && <p className="error" role="alert">{state.message}</p>}
      {state.result && <PredictionResult result={state.result} label={resultLabel} />}
      <p className="muted">Phần trăm là xác suất mô hình gán cho các nhãn trong bộ dữ liệu. Kết quả dùng cho mục đích học tập, không phải chẩn đoán y khoa.</p>
    </div>
  );
}
